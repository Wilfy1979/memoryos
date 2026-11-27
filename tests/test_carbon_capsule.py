"""Comprehensive unit, cryptographic, concurrency, CLI & live HTTP tests for Carbon Capsules."""

from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import base64
import copy
import http.client
import json
from http.server import ThreadingHTTPServer
from pathlib import Path
import sqlite3
import struct
import subprocess
import sys
import tempfile
import threading
import unittest
from unittest import mock
import zlib

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import apps.jupiter_studio as jupiter_studio
from apps.jupiter_studio_ui import STUDIO_HTML
from src.memoryos.carbon_capsule import (
    CAPSULE_SCHEMA,
    WEIGHTS_MAGIC,
    CapsuleEngine,
    CapsuleStateError,
    LedgerGateError,
    canonical_json,
    compute_checkpoint_hash,
    compute_merkle_inclusion_proof,
    compute_merkle_root,
    pack_frank_weights,
    sha256_hex,
    unpack_frank_weights,
    verify_against_local_ledger,
    verify_merkle_inclusion_proof,
    verify_proof_capsule,
)
from src.memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, TRAINING_CURRICULUM, FrankModel


def _recompute_all_hashes_after_edit(cap: dict) -> dict:
    """Adversary helper: recompute every SHA-256 link, Merkle root & envelope digest after editing a payload."""
    mut = copy.deepcopy(cap)
    prev_chk = ""
    prev_evt = mut["checkpoints"][0]["ledger_anchor"]["previous_hash"]
    for idx, c in enumerate(mut["checkpoints"]):
        c["step_index"] = idx
        c["prev_checkpoint_hash"] = prev_chk
        lp = c["ledger_anchor"]["payload"]
        lp["step_index"] = idx
        lp["prev_checkpoint_hash"] = prev_chk
        lp["checkpoint_payload_sha256"] = sha256_hex(canonical_json(c["payload"]))
        c["ledger_anchor"]["previous_hash"] = prev_evt
        evt_h = sha256_hex(prev_evt + canonical_json(lp))
        c["ledger_anchor"]["event_hash"] = evt_h
        chk_h = compute_checkpoint_hash(
            op_id=mut["op_id"],
            step_index=idx,
            stage=c["stage"],
            prev_checkpoint_hash=prev_chk,
            ledger_event_hash=evt_h,
            payload=c["payload"],
        )
        c["checkpoint_hash"] = chk_h
        prev_chk = chk_h
        prev_evt = evt_h

    leaves = [c["checkpoint_hash"] for c in mut["checkpoints"]]
    mut["merkle_root"] = compute_merkle_root(leaves)
    mut["checkpoint_count"] = len(leaves)
    for idx, c in enumerate(mut["checkpoints"]):
        c["merkle_proof"] = compute_merkle_inclusion_proof(leaves, idx)
    body_no_dig = {k: v for k, v in mut.items() if k != "capsule_digest_sha256"}
    mut["capsule_digest_sha256"] = sha256_hex(canonical_json(body_no_dig))
    return mut


class TestCarbonCryptographyAndCodec(unittest.TestCase):
    def test_rfc6962_merkle_tree_and_positional_inclusion_proofs(self) -> None:
        empty_root = compute_merkle_root([])
        self.assertEqual(len(empty_root), 64)

        for count in (1, 2, 3, 4, 5, 7, 8):
            leaves = [sha256_hex(f"leaf-{count}-{i}") for i in range(count)]
            root = compute_merkle_root(leaves)
            for idx in range(count):
                proof = compute_merkle_inclusion_proof(leaves, idx)
                self.assertTrue(
                    verify_merkle_inclusion_proof(
                        leaves[idx], proof, root, leaf_index=idx, total_leaves=count
                    )
                )
                if count > 1:
                    wrong_idx = (idx + 1) % count
                    self.assertFalse(
                        verify_merkle_inclusion_proof(
                            leaves[idx], proof, root, leaf_index=wrong_idx, total_leaves=count
                        )
                    )

    def test_frank_float64_codec_bit_exact_and_bomb_safe(self) -> None:
        frank = FrankModel.load(DEFAULT_FRANK_WEIGHTS_PATH)
        packed = pack_frank_weights(frank)
        self.assertEqual(packed["param_count"], 3246)
        unpacked, sha, cnt = unpack_frank_weights(
            packed["weights_blob_b64"], expected_sha256=packed["weights_sha256"]
        )
        self.assertEqual(sha, packed["weights_sha256"])
        self.assertEqual(cnt, 3246)
        self.assertEqual(frank.w1, unpacked.w1)
        self.assertEqual(frank.b1, unpacked.b1)
        self.assertEqual(frank.w2, unpacked.w2)
        self.assertEqual(frank.b2, unpacked.b2)

        # Decompression bomb (> 256 KB raw zeros) rejected safely without OOM
        bomb_b64 = base64.b64encode(zlib.compress(b"\x00" * (1024 * 1024), level=9)).decode("ascii")
        with self.assertRaises(ValueError) as ctx:
            unpack_frank_weights(bomb_b64)
        self.assertIn("256 KB", str(ctx.exception))

        # NaN weight frame rejected
        hdr = canonical_json(
            {"in_dim": 2, "hidden_dim": 2, "out_dim": 2, "intents": ["a", "b"], "model_name": "F", "version": "1"}
        ).encode("utf-8")
        nan_floats = [0.1] * 10 + [float("nan"), 0.0]  # 2*2 + 2 + 2*2 + 2 = 12 floats
        nan_frame = WEIGHTS_MAGIC + struct.pack("<I", len(hdr)) + hdr + struct.pack("<12d", *nan_floats)
        nan_b64 = base64.b64encode(zlib.compress(nan_frame)).decode("ascii")
        with self.assertRaises(ValueError):
            unpack_frank_weights(nan_b64)

        # Canonical JSON rejects NaN/Inf and normalizes -0.0 -> 0 (RFC 8785 JCS integer-valued floats)
        self.assertEqual(canonical_json({"x": -0.0}), '{"x":0}')
        self.assertEqual(canonical_json({"x": 0.0}), canonical_json({"x": -0.0}))
        with self.assertRaises(ValueError):
            canonical_json({"x": float("inf")})


class TestCapsuleLifecycleGatesDrainAndReplay(unittest.TestCase):
    def setUp(self) -> None:
        self.frank = FrankModel.load(DEFAULT_FRANK_WEIGHTS_PATH)
        self.gpu_tight = {"total_vram_mb": 8192, "free_vram_mb": 1400, "utilization_pct": 86.0, "temperature_c": 80.0}
        self.providers = {
            "providers": {"groq": {"ready": True}, "cloud": {"ready": True}, "ollama": {"ready": True}, "studio": {"ready": True}},
            "ollama_installed": ["qwen2.5-coder:7b"],
        }

    def test_continual_learning_time_travel_neural_replay(self) -> None:
        """Both pre-teach and post-teach capsules replay bit-for-bit after EWC weight updates."""
        with tempfile.TemporaryDirectory() as td:
            eng = CapsuleEngine(Path(td) / "timetravel.sqlite")
            model = FrankModel.load(DEFAULT_FRANK_WEIGHTS_PATH)
            phrase = "purge shader memory cache right before launching Starfield"

            b1 = eng.begin_run(phrase, frank_model=model, gpu_profile=self.gpu_tight, models_info=self.providers)
            eng.seal_output(b1["op_id"], executed_target=b1["plan"].primary_target, model_used="pre", content="ok1")
            cap_before = eng.export_capsule(b1["op_id"])

            # Mutate Frank-v1 weights via EWC + A-GEM continual learning
            model.fit_continual(
                [(phrase, "vram_reclaim")] * 4,
                replay_samples=TRAINING_CURRICULUM,
                epochs=45,
                lr=0.25,
                ewc_lambda=6.0,
                use_agem=True,
            )
            model.version = "1.0.0-taught-test"

            b2 = eng.begin_run(phrase, frank_model=model, gpu_profile=self.gpu_tight, models_info=self.providers)
            eng.seal_output(b2["op_id"], executed_target=b2["plan"].primary_target, model_used="post", content="ok2")
            cap_after = eng.export_capsule(b2["op_id"])

            self.assertNotEqual(
                cap_before["frank_router_proof"]["weights_sha256"],
                cap_after["frank_router_proof"]["weights_sha256"],
            )
            v_before = verify_proof_capsule(cap_before)
            v_after = verify_proof_capsule(cap_after)
            self.assertTrue(v_before["valid"], v_before)
            self.assertTrue(v_after["valid"], v_after)
            self.assertEqual(v_after["replay"]["replayed_frank_intent"], "vram_reclaim")
            self.assertEqual(v_before["replay"]["max_prob_delta"], 0.0)
            self.assertEqual(v_after["replay"]["max_prob_delta"], 0.0)

    def test_ledger_enforced_gate_blocks_sqlite_bypass_and_plan_toctou(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "gate_sec.sqlite"
            eng = CapsuleEngine(db_path)
            b = eng.begin_run(
                "Fix authentication bug in router.py",
                frank_model=self.frank,
                require_gate=True,
                gpu_profile=self.gpu_tight,
                models_info=self.providers,
            )
            op_id = b["op_id"]
            self.assertTrue(b["paused"])
            self.assertEqual(b["status"], "AWAITING_GATE")

            # 1. Direct SQLite status bypass (setting status='GATE_APPROVED' without ledger approval) MUST fail!
            conn = sqlite3.connect(str(db_path))
            conn.execute("UPDATE capsule_runs SET status = 'GATE_APPROVED' WHERE op_id = ?", (op_id,))
            conn.commit()
            conn.close()

            with self.assertRaises(LedgerGateError):
                eng.resume_run(op_id, lambda o, p, s: {"content": "should never execute"})

            # Restore AWAITING_GATE so we can test real ledger approval + TOCTOU attack
            conn = sqlite3.connect(str(db_path))
            conn.execute("UPDATE capsule_runs SET status = 'AWAITING_GATE' WHERE op_id = ?", (op_id,))
            conn.commit()
            conn.close()

            # Wrong gate_id rejected
            with self.assertRaises(LedgerGateError):
                eng.decide_gate(op_id, "APPROVED", gate_id="gate-wrong0000000")

            decided = eng.decide_gate(op_id, "APPROVED", reason="Security review passed")
            self.assertEqual(decided["status"], "GATE_APPROVED")

            # Double decision rejected
            with self.assertRaises(LedgerGateError):
                eng.decide_gate(op_id, "REJECTED")

            # 2. TOCTOU attack: mutate SEALED_PLAN primary_target in SQLite after approval -> MUST fail!
            conn = sqlite3.connect(str(db_path))
            orig_row = conn.execute(
                "SELECT payload_json FROM capsule_checkpoints WHERE op_id = ? AND step_index = 1", (op_id,)
            ).fetchone()
            tampered_plan = json.loads(orig_row[0])
            tampered_plan["primary_target"] = "ollama:evil:latest"
            conn.execute(
                "UPDATE capsule_checkpoints SET payload_json = ? WHERE op_id = ? AND step_index = 1",
                (json.dumps(tampered_plan), op_id),
            )
            conn.commit()
            with self.assertRaises(LedgerGateError):
                eng.resume_run(op_id, lambda o, p, s: {"content": "blocked"})

            # Restore clean SEALED_PLAN and verify legitimate resume + single-use guarantee
            conn.execute(
                "UPDATE capsule_checkpoints SET payload_json = ? WHERE op_id = ? AND step_index = 1",
                (orig_row[0], op_id),
            )
            conn.commit()
            conn.close()

            resumed = eng.resume_run(op_id, lambda o, p, s: {"content": "Patched cleanly.", "latency_ms": 9.5})
            self.assertEqual(resumed["status"], "COMPLETE")

            # Second resume attempt on already-completed run MUST fail
            with self.assertRaises(CapsuleStateError):
                eng.resume_run(op_id, lambda o, p, s: {"content": "replay attack"})

            cap = eng.export_capsule(op_id)
            self.assertTrue(verify_proof_capsule(cap)["valid"])
            self.assertTrue(verify_against_local_ledger(cap, eng.ledger)["valid"])

    def test_rejected_gate_and_drain_resume_with_interleaved_ledger_events(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "drain.sqlite"
            eng = CapsuleEngine(db_path)

            # Rejected gate permanently blocks execution
            g = eng.begin_run("Drop production tables", frank_model=self.frank, require_gate=True)
            eng.decide_gate(g["op_id"], "REJECTED", reason="Unsafe operation")
            with self.assertRaises(LedgerGateError):
                eng.resume_run(g["op_id"], lambda o, p, s: {"content": "never"})
            rej_cap = eng.export_capsule(g["op_id"])
            self.assertTrue(verify_proof_capsule(rej_cap)["valid"])

            # Graceful Drain Mode -> pauses incoming run -> interleaved ledger events -> lift drain -> resume
            eng.set_drain_mode(True, reason="Kernel upgrade")
            d_run = eng.begin_run(
                "Audit system architecture bottlenecks",
                frank_model=self.frank,
                gpu_profile=self.gpu_tight,
                models_info=self.providers,
            )
            self.assertTrue(d_run["paused"])
            self.assertEqual(d_run["status"], "PAUSED_DRAIN")

            # Cannot resume while still draining
            with self.assertRaises(CapsuleStateError):
                eng.resume_run(d_run["op_id"], lambda o, p, s: {"content": "too early"})

            # Interleave unrelated events in ImmutableLedger while paused
            eng.ledger.append({"event": "background_health_probe", "seq_note": 1})
            eng.ledger.append({"event": "background_health_probe", "seq_note": 2})

            eng.set_drain_mode(False, reason="Upgrade finished")
            out = eng.resume_run(d_run["op_id"], lambda o, p, s: {"content": "Architecture verified.", "latency_ms": 12.3})
            self.assertEqual(out["status"], "COMPLETE")

            cap = eng.export_capsule(d_run["op_id"])
            ver = verify_proof_capsule(cap)
            self.assertTrue(ver["valid"], ver)
            self.assertTrue(verify_against_local_ledger(cap, eng.ledger)["valid"])

    def test_zero_trust_verifier_catches_rehashed_route_forgery_and_gate_bypass(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            eng = CapsuleEngine(Path(td) / "adv.sqlite")
            b = eng.begin_run(
                "Write unit tests for HTTP POST handler in python",
                frank_model=self.frank,
                require_gate=True,
                gpu_profile=self.gpu_tight,
                models_info=self.providers,
            )
            eng.decide_gate(b["op_id"], "APPROVED")
            eng.resume_run(b["op_id"], lambda o, p, s: {"content": "Tests pass."})
            clean_cap = eng.export_capsule(b["op_id"])
            assert clean_cap is not None

            # Attack A: Adversary alters SEALED_PLAN.primary_target AND recomputes EVERY SHA-256 + Merkle hash!
            # Check 5 (deterministic Frank-v1 + planner neural replay) MUST still catch the lie!
            forged_route = copy.deepcopy(clean_cap)
            forged_route["checkpoints"][1]["payload"]["primary_target"] = "ollama:trojan-coder:7b"
            forged_route = _recompute_all_hashes_after_edit(forged_route)
            rep_route = verify_proof_capsule(forged_route)
            self.assertFalse(rep_route["valid"])
            self.assertTrue(rep_route["checks"]["checkpoint_hash_chain"]["passed"])
            self.assertTrue(rep_route["checks"]["merkle_root_proof"]["passed"])
            self.assertFalse(rep_route["checks"]["deterministic_neural_router_replay"]["passed"])

            # Attack B: Adversary strips LEDGER_GATE_APPROVED and recomputes all hashes -> Check 6 catches gate bypass!
            forged_gate = copy.deepcopy(clean_cap)
            forged_gate["checkpoints"] = [
                c for c in forged_gate["checkpoints"] if c["stage"] != "LEDGER_GATE_APPROVED"
            ]
            forged_gate = _recompute_all_hashes_after_edit(forged_gate)
            rep_gate = verify_proof_capsule(forged_gate)
            self.assertFalse(rep_gate["valid"])
            self.assertFalse(rep_gate["checks"]["ledger_gate_enforcement_proof"]["passed"])

            # Attack C: Malformed non-dict / empty / NaN inputs never crash verifier
            for junk in (None, [], "bad", 42, {}, {"schema": CAPSULE_SCHEMA, "checkpoints": "not-a-list"}):
                r = verify_proof_capsule(junk)
                self.assertFalse(r["valid"])


class TestCarbonCapsuleHTTPConcurrencyAndCLI(unittest.TestCase):
    def _req(
        self,
        port: int,
        method: str,
        path: str,
        body: bytes | None = None,
        headers: dict[str, str] | None = None,
    ) -> tuple[int, dict[str, str], bytes]:
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
        try:
            hdrs = dict(headers or {})
            if body is not None and "Content-Type" not in hdrs:
                hdrs["Content-Type"] = "application/json"
            conn.request(method, path, body=body, headers=hdrs)
            resp = conn.getresponse()
            raw = resp.read()
            return resp.status, {k.lower(): v for k, v in resp.getheaders()}, raw
        finally:
            conn.close()

    def test_ui_invariants_http_security_concurrency_and_cli_verifier(self) -> None:
        # UI invariants: Carbon Vault present, zero <svg tags
        self.assertIn("carbon-vault-stage", STUDIO_HTML)
        self.assertIn("Zero-Trust Third-Party Verifier", STUDIO_HTML)
        self.assertNotIn("<svg", STUDIO_HTML)

        with tempfile.TemporaryDirectory() as td:
            temp_db = Path(td) / "http_capsules.sqlite"
            with mock.patch.object(jupiter_studio, "_get_studio_db_path", return_value=temp_db):
                srv = ThreadingHTTPServer(("127.0.0.1", 0), jupiter_studio.JupiterStudioHandler)
                port = srv.server_address[1]
                th = threading.Thread(target=srv.serve_forever, daemon=True)
                th.start()
                try:
                    # 1. Foreign Origin blocked (403) across all capsule GET & POST endpoints
                    evil = {"Origin": "https://attacker.example"}
                    for ep in ("/api/capsules/status", "/api/capsules/op-123", "/api/capsules/op-123/export"):
                        st, _, _ = self._req(port, "GET", ep, headers=evil)
                        self.assertEqual(st, 403, f"Expected 403 on GET {ep}")
                    for ep in (
                        "/api/capsules/dispatch",
                        "/api/capsules/gate/decide",
                        "/api/capsules/drain",
                        "/api/capsules/resume",
                        "/api/capsules/verify",
                    ):
                        st, _, _ = self._req(port, "POST", ep, body=b"{}", headers={**evil, "Content-Type": "application/json"})
                        self.assertEqual(st, 403, f"Expected 403 on POST {ep}")

                    # 2. Input validation (400 / 404, never 500)
                    st, _, _ = self._req(port, "GET", "/api/capsules/bad%2Fpath")
                    self.assertEqual(st, 400)
                    st, _, _ = self._req(port, "GET", "/api/capsules/op-does-not-exist")
                    self.assertEqual(st, 404)
                    st, _, _ = self._req(port, "POST", "/api/capsules/drain", body=b'{"draining":"yes"}')
                    self.assertEqual(st, 400)
                    st, _, _ = self._req(port, "POST", "/api/capsules/dispatch", body=b'{"objective":""}')
                    self.assertEqual(st, 400)
                    st, _, _ = self._req(port, "POST", "/api/capsules/verify", body=b"{}")
                    self.assertEqual(st, 400)

                    # 3. Full Gated Capsule HTTP flow + Download + CLI Standalone Verification
                    st, _, raw = self._req(
                        port,
                        "POST",
                        "/api/capsules/dispatch",
                        body=json.dumps({
                            "objective": "Refactor SQLite ledger connection handling",
                            "target": "auto:d3",
                            "require_gate": True,
                        }).encode("utf-8"),
                    )
                    self.assertEqual(st, 200)
                    disp = json.loads(raw.decode("utf-8"))
                    self.assertTrue(disp["paused"])
                    self.assertEqual(disp["status"], "AWAITING_GATE")
                    gated_op = disp["op_id"]

                    # Resume before gate approval -> 409 Conflict
                    st, _, _ = self._req(
                        port,
                        "POST",
                        "/api/capsules/resume",
                        body=json.dumps({"op_id": gated_op}).encode("utf-8"),
                    )
                    self.assertEqual(st, 409)

                    # Approve gate & auto-execute
                    st, _, raw = self._req(
                        port,
                        "POST",
                        "/api/capsules/gate/decide",
                        body=json.dumps({
                            "op_id": gated_op,
                            "decision": "APPROVED",
                            "reason": "Verified route & zero-VRAM guard",
                            "auto_resume": True,
                        }).encode("utf-8"),
                    )
                    self.assertEqual(st, 200)
                    dec = json.loads(raw.decode("utf-8"))
                    self.assertTrue(dec["resumed"])
                    self.assertEqual(dec["status"], "COMPLETE")

                    # Export with ?download=1 & verify via HTTP + standalone CLI subprocess
                    st, hdrs, jproof_bytes = self._req(
                        port, "GET", f"/api/capsules/{gated_op}/export?download=1"
                    )
                    self.assertEqual(st, 200)
                    self.assertIn(".jproof.json", hdrs.get("content-disposition", ""))
                    jproof_doc = json.loads(jproof_bytes.decode("utf-8"))

                    st, _, ver_raw = self._req(
                        port,
                        "POST",
                        "/api/capsules/verify",
                        body=json.dumps({"capsule": jproof_doc, "check_local_ledger": True}).encode("utf-8"),
                    )
                    self.assertEqual(st, 200)
                    ver_doc = json.loads(ver_raw.decode("utf-8"))
                    self.assertTrue(ver_doc["valid"], ver_doc)
                    self.assertTrue(ver_doc["checks"]["local_ledger_membership"]["passed"])

                    jproof_file = Path(td) / f"{gated_op}.jproof.json"
                    jproof_file.write_bytes(jproof_bytes)
                    cli_ok = subprocess.run(
                        [sys.executable, "-B", "-m", "src.memoryos.carbon_capsule", "verify", str(jproof_file), "--json"],
                        cwd=str(REPO_ROOT),
                        capture_output=True,
                        text=True,
                        timeout=20,
                    )
                    self.assertEqual(cli_ok.returncode, 0, cli_ok.stderr)
                    self.assertTrue(json.loads(cli_ok.stdout)["valid"])

                    # Tamper file on disk -> CLI exits 1
                    tampered_file = Path(td) / "tampered.jproof.json"
                    bad_doc = copy.deepcopy(jproof_doc)
                    bad_doc["checkpoints"][1]["payload"]["primary_target"] = "ollama:rogue:7b"
                    tampered_file.write_text(json.dumps(bad_doc), encoding="utf-8")
                    cli_bad = subprocess.run(
                        [sys.executable, "-B", "-m", "src.memoryos.carbon_capsule", "verify", str(tampered_file)],
                        cwd=str(REPO_ROOT),
                        capture_output=True,
                        text=True,
                        timeout=20,
                    )
                    self.assertEqual(cli_bad.returncode, 1)

                    # 4. Drain + batch resume HTTP flow
                    st, _, _ = self._req(port, "POST", "/api/capsules/drain", body=b'{"draining":true,"reason":"maint"}')
                    self.assertEqual(st, 200)
                    st, _, d_raw = self._req(
                        port,
                        "POST",
                        "/api/capsules/dispatch",
                        body=json.dumps({"objective": "Check VRAM headroom"}).encode("utf-8"),
                    )
                    d_doc = json.loads(d_raw.decode("utf-8"))
                    self.assertTrue(d_doc["paused"])
                    self.assertEqual(d_doc["status"], "PAUSED_DRAIN")

                    # Batch resume while still draining -> 409
                    st, _, _ = self._req(port, "POST", "/api/capsules/resume", body=b'{"resume_all_drained":true}')
                    self.assertEqual(st, 409)

                    self._req(port, "POST", "/api/capsules/drain", body=b'{"draining":false}')
                    st, _, res_all_raw = self._req(port, "POST", "/api/capsules/resume", body=b'{"resume_all_drained":true}')
                    self.assertEqual(st, 200)
                    self.assertEqual(json.loads(res_all_raw.decode("utf-8"))["resumed_count"], 1)

                    # 5. Live /api/chat/stream (auto-seals capsule) + 8-thread concurrent dispatch torture
                    st, _, sse_raw = self._req(
                        port,
                        "POST",
                        "/api/chat/stream",
                        body=json.dumps({"prompt": "Check local GPU VRAM", "target": "studio:frank"}).encode("utf-8"),
                    )
                    self.assertEqual(st, 200)
                    sse_txt = sse_raw.decode("utf-8")
                    self.assertIn('"capsule_sealed": true', sse_txt)

                    def _dispatch_worker(i: int) -> bool:
                        s, _, r = self._req(
                            port,
                            "POST",
                            "/api/capsules/dispatch",
                            body=json.dumps({"objective": f"Concurrent audit task #{i}", "target": "studio:frank"}).encode("utf-8"),
                        )
                        if s != 200:
                            return False
                        op = json.loads(r.decode("utf-8"))["op_id"]
                        s2, _, exp = self._req(port, "GET", f"/api/capsules/{op}/export")
                        return s2 == 200 and verify_proof_capsule(json.loads(exp.decode("utf-8")))["valid"]

                    with ThreadPoolExecutor(max_workers=8) as pool:
                        outcomes = list(pool.map(_dispatch_worker, range(12)))
                    self.assertTrue(all(outcomes))

                    st, _, lv_raw = self._req(port, "GET", "/api/ledger/verify")
                    self.assertEqual(st, 200)
                    self.assertTrue(json.loads(lv_raw.decode("utf-8"))["valid"])
                finally:
                    srv.shutdown()
                    srv.server_close()


if __name__ == "__main__":
    unittest.main()
