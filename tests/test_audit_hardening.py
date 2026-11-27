"""Hardening & audit tests for NeuralTracer, LocalContextBridge, MCP stdio audit ledger, and AMD DevCloud tunnel check."""

from __future__ import annotations

import json
import os
import subprocess
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from src.memoryos.control_plane import ImmutableLedger
from src.memoryos.local_context_bridge import LocalContextBridge
from src.memoryos.mcp_stdio import _record_review_audit
from src.memoryos.neural_trace import NeuralTracer, TraceEvent

REPO_ROOT = Path(__file__).resolve().parents[1]


class TestAuditHardening(unittest.TestCase):
    def test_neural_tracer_thread_safety_and_stats(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "trace.sqlite"
            tracer = NeuralTracer(db_path=db_path)
            try:
                errors = []

                def _worker(idx: int) -> None:
                    try:
                        tracer.emit(
                            TraceEvent(
                                event_type="ROUTER_DECISION",
                                actor="Frank-v1",
                                decision=f"target-{idx}",
                                reasoning=["zero-vram", "thread-safe"],
                                latency_ms=0.35 + idx * 0.01,
                                tokens_in=16,
                                tokens_out=32,
                            )
                        )
                    except Exception as exc:
                        errors.append(exc)

                threads = [threading.Thread(target=_worker, args=(i,)) for i in range(12)]
                for th in threads:
                    th.start()
                for th in threads:
                    th.join(timeout=5)

                self.assertEqual(errors, [])
                traces = tracer.get_session_traces(limit=50)
                self.assertEqual(len(traces), 12)
                st = tracer.stats()
                self.assertEqual(st["total_traces"], 12)
                self.assertEqual(st["total_tokens_in"], 12 * 16)
                self.assertEqual(st["total_tokens_out"], 12 * 32)
            finally:
                tracer.close()

            # get_tracer singleton lock & explicit db_path switching
            import src.memoryos.neural_trace as nt
            db2 = Path(td) / "trace2.sqlite"
            t1 = nt.get_tracer(db_path=db_path)
            t2 = nt.get_tracer(db_path=db2)
            self.assertEqual(t2.db_path, db2)
            t2.close()
            nt._tracer_instance = None

    def test_local_context_bridge_index_query_and_path_isolation(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            root = Path(td) / "ws"
            root.mkdir()
            (root / "notes.md").write_text("Frank-v1 routes coding tasks with 0 MB VRAM.", encoding="utf-8")
            (root / "ignore.bin").write_bytes(b"\x00\x01\x02")
            outside = Path(td) / "secret.md"
            outside.write_text("Should never be indexed", encoding="utf-8")

            manifest = Path(td) / "manifest.json"
            manifest.write_text(
                json.dumps({
                    "allowed_workspaces": [str(root)],
                    "allowed_extensions": [".md", ".py"],
                    "ignored_dirs": [".git"],
                    "max_file_size_kb": 64,
                }),
                encoding="utf-8",
            )
            db_path = Path(td) / "bridge.sqlite"
            bridge = LocalContextBridge(manifest_path=manifest, db_path=db_path)
            self.assertTrue(bridge._is_path_allowed(root / "notes.md"))
            self.assertFalse(bridge._is_path_allowed(outside))

            def _fake_embed(text: str):
                low = text.lower()
                return [1.0, 0.0, 0.0] if "frank" in low else [0.0, 1.0, 0.0]

            with patch.object(bridge, "_get_cpu_embedding", side_effect=_fake_embed):
                stats = bridge.index_workspaces()
                self.assertEqual(stats["files_indexed"], 1)
                res = bridge.query("How does Frank-v1 route?", top_k=2)
                self.assertEqual(len(res["results"]), 1)
                self.assertGreater(res["results"][0]["score"], 0.99)
                self.assertIn("0 MB VRAM", res["results"][0]["content"])
                # Dimension mismatch must safely return 0.0 instead of truncated dot product
                self.assertEqual(bridge._cosine_similarity((1.0, 0.0), (1.0, 0.0, 0.0)), 0.0)

    def test_mcp_stdio_record_review_audit_persists_hash_chain(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            db_path = Path(td) / "mcp_audit.sqlite"
            with patch.dict(os.environ, {"QUIET_ADVISOR_DB": str(db_path)}):
                _record_review_audit({
                    "primary_model": "cloud:DeepSeek-V4.1-Flash",
                    "reviewer_model": "groq:llama-3.3-70b-versatile",
                    "verdict": "PASS",
                    "confidence": 94,
                })
            ledger = ImmutableLedger(db_path=db_path)
            check = ledger.verify()
            self.assertTrue(check["valid"])
            self.assertEqual(check["event_count"], 1)

    def test_connect_amd_devcloud_script_check_and_validation(self) -> None:
        script = REPO_ROOT / "scripts" / "connect_amd_devcloud.sh"
        self.assertTrue(script.is_file())
        res = subprocess.run(
            ["bash", str(script), "--check"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("gpu-mi300x1-192gb-devcloud", res.stdout)
        self.assertIn("amddeveloperclou-rocm102", res.stdout)
        self.assertIn("atl1", res.stdout)

        bad = subprocess.run(
            ["bash", str(script), "--bad-flag"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(bad.returncode, 2)

        bad_port = subprocess.run(
            ["bash", str(script), "--check"],
            cwd=str(REPO_ROOT),
            env={**os.environ, "VLLM_PORT": "notaport"},
            capture_output=True,
            text=True,
            timeout=10,
        )
        self.assertEqual(bad_port.returncode, 2)


if __name__ == "__main__":
    unittest.main()
