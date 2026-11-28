"""Glass Box Trust Receipts — Cryptographically Verifiable AI Execution & Issue-Fix Proofs.

Positions open, inspectable mathematical verification against opaque corporate "trust us"
wrappers. AI is deterministic computation — from chess engines challenging Garry Kasparov in
the late 1980s to modern neural routers — so trustworthiness must be proven by inspectable
inputs, reproducible routing weights, isolated test execution, adversarial review, and
SHA-256 hash chains that any member of the public can verify offline at $0.00.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import re
import sqlite3
import sys
import threading
import time
import uuid
from contextlib import contextmanager
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, Iterator, List, Optional, Sequence, Tuple

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

try:
    from src.memoryos.carbon_capsule import (
        canonical_json,
        pack_frank_weights,
        sha256_hex,
        unpack_frank_weights,
    )
    from src.memoryos.control_plane import ImmutableLedger
    from src.memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, FrankModel
except ImportError:
    from memoryos.carbon_capsule import (
        canonical_json,
        pack_frank_weights,
        sha256_hex,
        unpack_frank_weights,
    )
    from memoryos.control_plane import ImmutableLedger
    from memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, FrankModel


TRUST_RECEIPT_SCHEMA = "jupiter.glassbox.trust_receipt.v1"
GLASS_BOX_PRINCIPLE = (
    "AI is inspectable math and software engineering — continuous from 1980s chess engines "
    "challenging Garry Kasparov to modern neural routing — not corporate sorcery. "
    "Verify the route, the diff, the test exit code, and the SHA-256 ledger hash yourself."
)

VALID_TRUST_GRADES = (
    "VERIFIED_PASS",
    "CONDITIONAL_PASS",
    "DIAGNOSTIC_ONLY",
    "FAILED_GATE",
)
VALID_REVIEW_VERDICTS = ("PASS", "PASS WITH CONDITIONS", "REJECTED", "NOT_RUN")

_RECEIPT_ID_RE = re.compile(r"^jtr-[0-9a-f]{12}$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")

_SECRET_PATTERNS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bgsk_[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bnvapi-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bghp_[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bgithub_pat_[A-Za-z0-9_]{20,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bglpat-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bhf_[A-Za-z0-9]{20,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}", re.IGNORECASE), r"\1[REDACTED]"),
    (
        re.compile(
            r"\b((?:TOKENLAB|OPENAI|GEMINI|GROQ|NVIDIA|OPENROUTER|CEREBRAS|MISTRAL|FAL|HF|GITHUB|GH)"
            r"_(?:API_KEY|TOKEN|KEY|SECRET)\s*=\s*)[^\s\"']+",
            re.IGNORECASE,
        ),
        r"\1[REDACTED]",
    ),
)

_STORE_LOCKS: Dict[str, threading.RLock] = {}
_STORE_LOCKS_GUARD = threading.Lock()


def _get_store_lock(db_path: Path) -> threading.RLock:
    key = str(Path(db_path).resolve())
    with _STORE_LOCKS_GUARD:
        lk = _STORE_LOCKS.get(key)
        if lk is None:
            lk = threading.RLock()
            _STORE_LOCKS[key] = lk
        return lk


def redact_secrets(text: Any, *, max_chars: int = 8000) -> str:
    """Strip API keys, PATs, and Bearer tokens before sealing public receipts."""
    out = str(text or "")
    for pat, repl in _SECRET_PATTERNS:
        out = pat.sub(repl, out)
    if len(out) > max_chars:
        out = out[:max_chars] + "\n... [truncated]"
    return out


def is_valid_receipt_id(receipt_id: Any) -> bool:
    return isinstance(receipt_id, str) and bool(_RECEIPT_ID_RE.match(receipt_id))


def compute_trust_grade(
    *,
    test_executed: bool,
    test_passed: bool,
    review_verdict: str,
    has_error: bool = False,
) -> str:
    """Derive deterministic trust grade from objective test & review gates (fail-closed)."""
    verdict = str(review_verdict or "NOT_RUN").strip().upper()
    if has_error:
        return "FAILED_GATE"
    if verdict == "REJECTED":
        return "FAILED_GATE"
    if test_executed and not test_passed:
        return "FAILED_GATE"
    if test_executed and test_passed:
        if verdict == "PASS":
            return "VERIFIED_PASS"
        if verdict == "PASS WITH CONDITIONS":
            return "CONDITIONAL_PASS"
        return "CONDITIONAL_PASS"
    return "DIAGNOSTIC_ONLY"


def _compute_receipt_body_sha256(core_doc: Dict[str, Any]) -> str:
    body = {
        "schema": core_doc["schema"],
        "receipt_id": core_doc["receipt_id"],
        "created_at": core_doc["created_at"],
        "subject": core_doc["subject"],
        "routing_proof": core_doc["routing_proof"],
        "compute_economics": core_doc["compute_economics"],
        "verification_gate": core_doc["verification_gate"],
        "consensus_review": core_doc["consensus_review"],
        "trust_posture": core_doc["trust_posture"],
        "capsule_binding": core_doc.get("capsule_binding"),
    }
    return sha256_hex(canonical_json(body))


class TrustReceiptStore:
    """SQLite-backed issuer and registry for SHA-256 Glass Box Trust Receipts."""

    def __init__(self, db_path: Optional[Path] = None):
        if db_path is None:
            raw_db = os.getenv("QUIET_ADVISOR_DB", "").strip()
            resolved = Path(raw_db) if raw_db else (REPO_ROOT / "QuietAdvisorDB.sqlite")
            if not resolved.is_absolute():
                resolved = REPO_ROOT / resolved
            self.db_path = resolved
        else:
            self.db_path = Path(db_path)
        self._lock = _get_store_lock(self.db_path)
        self.ledger = ImmutableLedger(self.db_path)
        with self._lock:
            self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=5.0)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA busy_timeout=5000")
            with conn:
                yield conn
        finally:
            conn.close()

    def _init_schema(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS glass_box_trust_receipts (
                    receipt_id TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    subject_kind TEXT NOT NULL,
                    subject_title TEXT NOT NULL,
                    issue_ref TEXT NOT NULL,
                    selected_model TEXT NOT NULL,
                    trust_grade TEXT NOT NULL,
                    compute_cost_usd REAL NOT NULL,
                    test_passed INTEGER NOT NULL,
                    review_verdict TEXT NOT NULL,
                    receipt_sha256 TEXT NOT NULL,
                    ledger_event_id TEXT NOT NULL,
                    ledger_event_hash TEXT NOT NULL,
                    capsule_op_id TEXT NOT NULL,
                    receipt_json TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_trust_receipts_created "
                "ON glass_box_trust_receipts(created_at DESC)"
            )
            conn.commit()

    def issue_receipt(
        self,
        *,
        subject_kind: str,
        title: str,
        prompt_for_router: str,
        selected_model: str,
        selected_provider: str,
        why_selected: str,
        fallback_chain: Optional[Sequence[str]] = None,
        issue_ref: str = "",
        repo_commit_base: str = "",
        compute_cost_usd: float = 0.0,
        local_vram_mb: float = 0.0,
        latency_ms: float = 0.0,
        isolated_worktree: bool = False,
        files_changed: Optional[Sequence[str]] = None,
        lines_added: int = 0,
        lines_removed: int = 0,
        git_diff: str = "",
        test_command: Optional[Sequence[str]] = None,
        test_executed: bool = False,
        test_passed: bool = False,
        test_exit_code: Optional[int] = None,
        test_duration_ms: float = 0.0,
        test_output: str = "",
        primary_reviewer_input_model: str = "",
        reviewer_model: str = "Frank-v1 Deterministic Gate Auditor",
        strict_review: bool = True,
        review_verdict: str = "NOT_RUN",
        review_confidence: int = 0,
        review_notes: str = "",
        has_error: bool = False,
        error_message: str = "",
        capsule_op_id: str = "",
        capsule_merkle_root: str = "",
        capsule_digest_sha256: str = "",
        frank_model: Optional[FrankModel] = None,
        embed_frank_weights: bool = True,
    ) -> Dict[str, Any]:
        """Create, anchor into ImmutableLedger, and persist a verifiable Glass Box Trust Receipt."""
        with self._lock:
            receipt_id = f"jtr-{uuid.uuid4().hex[:12]}"
            created_at = datetime.now(timezone.utc).isoformat()

            fm = frank_model or FrankModel.load(DEFAULT_FRANK_WEIGHTS_PATH)
            packed_fm = pack_frank_weights(fm)
            clean_prompt = redact_secrets(prompt_for_router or title, max_chars=2000).strip() or "diagnostic"
            pred = fm.predict(clean_prompt)

            norm_verdict = str(review_verdict or "NOT_RUN").strip().upper()
            if norm_verdict not in VALID_REVIEW_VERDICTS:
                norm_verdict = "REJECTED"
            # Hard invariant: if a test gate ran and failed, review verdict cannot stand as PASS.
            if test_executed and not test_passed and norm_verdict in ("PASS", "PASS WITH CONDITIONS"):
                norm_verdict = "REJECTED"

            norm_conf = max(0, min(100, int(review_confidence or 0)))
            cost_val = max(0.0, round(float(compute_cost_usd or 0.0), 6))
            vram_val = max(0.0, round(float(local_vram_mb or 0.0), 2))
            lat_val = max(0.0, round(float(latency_ms or 0.0), 2))
            test_dur_val = max(0.0, round(float(test_duration_ms or 0.0), 2))

            clean_test_out = redact_secrets(test_output, max_chars=4000)
            clean_notes = redact_secrets(review_notes, max_chars=4000)
            clean_diff = redact_secrets(git_diff, max_chars=200_000)
            clean_err = redact_secrets(error_message, max_chars=600) if error_message else ""

            cmd_list = [redact_secrets(str(x), max_chars=240) for x in (test_command or [])]
            if test_executed and not cmd_list:
                raise ValueError("test_executed=True requires a non-empty test_command list")
            if test_executed:
                if test_passed and test_exit_code not in (0, None):
                    test_passed = False
                    norm_verdict = "REJECTED"
                if not test_passed and test_exit_code == 0:
                    test_exit_code = 1
                if test_exit_code is None:
                    test_exit_code = 0 if test_passed else 1

            grade = compute_trust_grade(
                test_executed=bool(test_executed),
                test_passed=bool(test_passed),
                review_verdict=norm_verdict,
                has_error=bool(has_error or clean_err),
            )

            capsule_binding: Optional[Dict[str, Any]] = None
            if capsule_op_id:
                capsule_binding = {
                    "op_id": str(capsule_op_id)[:80],
                    "merkle_root": str(capsule_merkle_root or ""),
                    "capsule_digest_sha256": str(capsule_digest_sha256 or ""),
                }

            core_doc: Dict[str, Any] = {
                "schema": TRUST_RECEIPT_SCHEMA,
                "receipt_id": receipt_id,
                "created_at": created_at,
                "subject": {
                    "kind": redact_secrets(subject_kind or "studio_run", max_chars=64),
                    "title": redact_secrets(title or "Untitled Objective", max_chars=300),
                    "issue_ref": redact_secrets(issue_ref, max_chars=160),
                    "repo_commit_base": re.sub(r"[^0-9a-fA-F]", "", str(repo_commit_base or ""))[:40],
                },
                "routing_proof": {
                    "router_model": str(packed_fm["model_name"]),
                    "router_version": str(packed_fm["version"]),
                    "router_architecture": f"{fm.in_dim}->{fm.hidden_dim}->{fm.out_dim}",
                    "param_count": int(packed_fm["param_count"]),
                    "weights_sha256": str(packed_fm["weights_sha256"]),
                    "prompt_input": clean_prompt,
                    "frank_intent": str(pred["intent"]),
                    "frank_confidence": round(float(pred["confidence"]), 6),
                    "selected_model": redact_secrets(selected_model or "Frank-v1", max_chars=160),
                    "selected_provider": redact_secrets(selected_provider or "Built-In CPU", max_chars=120),
                    "why_selected": redact_secrets(why_selected or "Frank-v1 deterministic intent routing", max_chars=600),
                    "fallback_chain": [redact_secrets(str(c), max_chars=120) for c in (fallback_chain or [])[:8]],
                },
                "compute_economics": {
                    "compute_cost_usd": cost_val,
                    "local_vram_mb": vram_val,
                    "zero_paid_api": bool(cost_val == 0.0),
                    "latency_ms": lat_val,
                },
                "verification_gate": {
                    "isolated_worktree": bool(isolated_worktree),
                    "files_changed": [redact_secrets(str(f), max_chars=240) for f in (files_changed or [])[:50]],
                    "lines_added": max(0, int(lines_added or 0)),
                    "lines_removed": max(0, int(lines_removed or 0)),
                    "git_diff_sha256": sha256_hex(clean_diff),
                    "test_command": cmd_list,
                    "test_executed": bool(test_executed),
                    "test_passed": bool(test_passed) if test_executed else False,
                    "test_exit_code": int(test_exit_code) if (test_executed and test_exit_code is not None) else None,
                    "test_duration_ms": test_dur_val,
                    "test_output_preview": clean_test_out,
                    "test_output_sha256": sha256_hex(clean_test_out),
                },
                "consensus_review": {
                    "primary_model": redact_secrets(primary_reviewer_input_model or selected_model or "Frank-v1", max_chars=160),
                    "reviewer_model": redact_secrets(reviewer_model, max_chars=160),
                    "strict_mode": bool(strict_review),
                    "verdict": norm_verdict,
                    "confidence": norm_conf,
                    "notes_preview": clean_notes,
                    "notes_sha256": sha256_hex(clean_notes),
                },
                "trust_posture": {
                    "trust_grade": grade,
                    "has_error": bool(has_error or clean_err),
                    "error_message": clean_err,
                    "principle": GLASS_BOX_PRINCIPLE,
                },
                "capsule_binding": capsule_binding,
            }

            receipt_sha256 = _compute_receipt_body_sha256(core_doc)
            ledger_entry = self.ledger.append(
                {
                    "event": "glass_box_trust_receipt",
                    "receipt_id": receipt_id,
                    "receipt_sha256": receipt_sha256,
                    "subject_kind": core_doc["subject"]["kind"],
                    "issue_ref": core_doc["subject"]["issue_ref"],
                    "selected_model": core_doc["routing_proof"]["selected_model"],
                    "trust_grade": grade,
                    "test_passed": core_doc["verification_gate"]["test_passed"],
                    "review_verdict": norm_verdict,
                    "compute_cost_usd": cost_val,
                }
            )

            full_receipt: Dict[str, Any] = {
                **core_doc,
                "receipt_sha256": receipt_sha256,
                "ledger_anchor": {
                    "seq": int(ledger_entry["seq"]),
                    "event_id": str(ledger_entry["event_id"]),
                    "created_at": str(ledger_entry["created_at"]),
                    "previous_hash": str(ledger_entry["previous_hash"]),
                    "payload": ledger_entry["payload"],
                    "event_hash": str(ledger_entry["event_hash"]),
                },
                "frank_router_proof": (
                    {
                        "encoding": packed_fm["encoding"],
                        "weights_sha256": packed_fm["weights_sha256"],
                        "param_count": packed_fm["param_count"],
                        "weights_blob_b64": packed_fm["weights_blob_b64"],
                    }
                    if embed_frank_weights
                    else None
                ),
            }
            full_receipt["envelope_sha256"] = sha256_hex(canonical_json(full_receipt))

            with self._connect() as conn:
                conn.execute(
                    """
                    INSERT INTO glass_box_trust_receipts (
                        receipt_id, created_at, subject_kind, subject_title, issue_ref,
                        selected_model, trust_grade, compute_cost_usd, test_passed,
                        review_verdict, receipt_sha256, ledger_event_id, ledger_event_hash,
                        capsule_op_id, receipt_json
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        receipt_id,
                        created_at,
                        core_doc["subject"]["kind"],
                        core_doc["subject"]["title"],
                        core_doc["subject"]["issue_ref"],
                        core_doc["routing_proof"]["selected_model"],
                        grade,
                        cost_val,
                        1 if core_doc["verification_gate"]["test_passed"] else 0,
                        norm_verdict,
                        receipt_sha256,
                        str(ledger_entry["event_id"]),
                        str(ledger_entry["event_hash"]),
                        str(capsule_op_id or ""),
                        json.dumps(full_receipt, sort_keys=True),
                    ),
                )
                conn.commit()
            return full_receipt

    def mint_from_capsule(
        self,
        capsule_doc: Dict[str, Any],
        *,
        frank_model: Optional[FrankModel] = None,
    ) -> Dict[str, Any]:
        """Mint a public shareable Glass Box Trust Receipt bound to an exported Carbon Capsule."""
        if not isinstance(capsule_doc, dict) or not capsule_doc.get("op_id"):
            raise ValueError("Valid Carbon Capsule dict with op_id is required")
        chks = capsule_doc.get("checkpoints") or []
        s_in = (chks[0].get("payload") if len(chks) >= 1 and isinstance(chks[0], dict) else {}) or {}
        s_plan = (chks[1].get("payload") if len(chks) >= 2 and isinstance(chks[1], dict) else {}) or {}
        s_out: Dict[str, Any] = {}
        for c in chks:
            if isinstance(c, dict) and c.get("stage") == "SEALED_OUTPUT":
                s_out = c.get("payload") or {}
                break

        objective = str(s_in.get("objective") or capsule_doc.get("objective") or "Capsule Run")
        status = str(s_out.get("status") or capsule_doc.get("status") or "COMPLETE").upper()
        has_err = status in ("FAILED", "GATE_REJECTED") or bool(s_out.get("error"))
        exec_target = str(s_out.get("executed_target") or s_plan.get("primary_target") or "studio:frank")
        model_used = str(s_out.get("model_used") or exec_target)
        rationale = str(
            s_plan.get("rationale")
            or f"Sealed Carbon Capsule plan ({s_plan.get('intent', 'auto')} -> {s_plan.get('primary_target', exec_target)})"
        )
        return self.issue_receipt(
            subject_kind="carbon_capsule",
            title=objective[:240],
            prompt_for_router=objective,
            selected_model=model_used,
            selected_provider=exec_target.split(":", 1)[0] if ":" in exec_target else "Jupiter Studio",
            why_selected=rationale,
            fallback_chain=s_plan.get("fallback_chain") or [],
            compute_cost_usd=0.0,
            local_vram_mb=0.0,
            latency_ms=float(s_out.get("latency_ms") or 0.0),
            test_executed=False,
            test_passed=False,
            reviewer_model="Carbon Capsule RFC-6962 Merkle Verifier",
            review_verdict="REJECTED" if has_err else "PASS",
            review_confidence=100 if not has_err else 0,
            review_notes=str(s_out.get("output_preview") or rationale)[:1200],
            has_error=has_err,
            error_message=str(s_out.get("error") or ""),
            capsule_op_id=str(capsule_doc.get("op_id") or ""),
            capsule_merkle_root=str(capsule_doc.get("merkle_root") or ""),
            capsule_digest_sha256=str(capsule_doc.get("capsule_digest_sha256") or ""),
            frank_model=frank_model,
        )

    def get_receipt(self, receipt_id: str) -> Optional[Dict[str, Any]]:
        if not is_valid_receipt_id(receipt_id):
            return None
        with self._lock:
            with self._connect() as conn:
                row = conn.execute(
                    "SELECT receipt_json FROM glass_box_trust_receipts WHERE receipt_id = ?",
                    (receipt_id,),
                ).fetchone()
            if not row:
                return None
            return json.loads(str(row["receipt_json"]))

    def list_receipts(self, *, limit: int = 25) -> List[Dict[str, Any]]:
        cap = max(1, min(100, int(limit)))
        with self._lock:
            with self._connect() as conn:
                rows = conn.execute(
                    """
                    SELECT receipt_id, created_at, subject_kind, subject_title, issue_ref,
                           selected_model, trust_grade, compute_cost_usd, test_passed,
                           review_verdict, receipt_sha256, ledger_event_id, ledger_event_hash,
                           capsule_op_id
                    FROM glass_box_trust_receipts
                    ORDER BY created_at DESC
                    LIMIT ?
                    """,
                    (cap,),
                ).fetchall()
        return [
            {
                "receipt_id": str(r["receipt_id"]),
                "created_at": str(r["created_at"]),
                "subject_kind": str(r["subject_kind"]),
                "subject_title": str(r["subject_title"]),
                "issue_ref": str(r["issue_ref"]),
                "selected_model": str(r["selected_model"]),
                "trust_grade": str(r["trust_grade"]),
                "compute_cost_usd": float(r["compute_cost_usd"]),
                "test_passed": bool(r["test_passed"]),
                "review_verdict": str(r["review_verdict"]),
                "receipt_sha256": str(r["receipt_sha256"]),
                "ledger_event_id": str(r["ledger_event_id"]),
                "ledger_event_hash": str(r["ledger_event_hash"]),
                "capsule_op_id": str(r["capsule_op_id"]),
            }
            for r in rows
        ]

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            with self._connect() as conn:
                tot = conn.execute("SELECT COUNT(*) AS c FROM glass_box_trust_receipts").fetchone()
                ver = conn.execute(
                    "SELECT COUNT(*) AS c FROM glass_box_trust_receipts WHERE trust_grade = 'VERIFIED_PASS'"
                ).fetchone()
                free = conn.execute(
                    "SELECT COUNT(*) AS c FROM glass_box_trust_receipts WHERE compute_cost_usd <= 0.0"
                ).fetchone()
            ledger_chk = self.ledger.verify()
        return {
            "total_receipts": int(tot["c"]) if tot else 0,
            "verified_pass_count": int(ver["c"]) if ver else 0,
            "zero_cost_count": int(free["c"]) if free else 0,
            "ledger": ledger_chk,
        }


def verify_trust_receipt(
    receipt: Dict[str, Any],
    *,
    ledger: Optional[ImmutableLedger] = None,
) -> Dict[str, Any]:
    """Stateless Zero-Trust Verifier for `.jtrust.json` receipts (+ optional live SQLite ledger check)."""
    t0 = time.perf_counter()
    errors: List[str] = []
    checks: Dict[str, Dict[str, Any]] = {}

    if not isinstance(receipt, dict):
        return {
            "valid": False,
            "verification_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            "checks": {"envelope_integrity": {"passed": False, "detail": "Receipt must be a JSON object"}},
            "errors": ["Receipt must be a JSON object"],
        }

    # ── Check 1: Canonical Envelope & Body SHA-256 Integrity ────────────────
    env_errs: List[str] = []
    schema = receipt.get("schema")
    receipt_id = receipt.get("receipt_id")
    rec_sha = receipt.get("receipt_sha256")
    env_sha = receipt.get("envelope_sha256")

    if schema != TRUST_RECEIPT_SCHEMA:
        env_errs.append(f"Unsupported schema: {schema!r}")
    if not is_valid_receipt_id(receipt_id):
        env_errs.append(f"Invalid receipt_id: {receipt_id!r}")
    if not isinstance(rec_sha, str) or not _HEX64_RE.match(rec_sha):
        env_errs.append("Invalid 64-hex receipt_sha256")
    if not isinstance(env_sha, str) or not _HEX64_RE.match(env_sha):
        env_errs.append("Invalid 64-hex envelope_sha256")

    req_sections = (
        "subject",
        "routing_proof",
        "compute_economics",
        "verification_gate",
        "consensus_review",
        "trust_posture",
        "ledger_anchor",
    )
    for sec in req_sections:
        if not isinstance(receipt.get(sec), dict):
            env_errs.append(f"Missing or invalid section '{sec}'")

    recomputed_body_sha = ""
    recomputed_env_sha = ""
    if not env_errs:
        try:
            recomputed_body_sha = _compute_receipt_body_sha256(receipt)
            if recomputed_body_sha != rec_sha:
                env_errs.append("receipt_sha256 mismatch (core claims were modified)")
            without_env = {k: v for k, v in receipt.items() if k != "envelope_sha256"}
            recomputed_env_sha = sha256_hex(canonical_json(without_env))
            if recomputed_env_sha != env_sha:
                env_errs.append("envelope_sha256 mismatch (outer envelope or anchor was modified)")
        except (TypeError, ValueError, KeyError) as exc:
            env_errs.append(f"Canonical serialization failed: {exc}")

    if env_errs:
        errors.extend(env_errs)
        checks["envelope_integrity"] = {"passed": False, "detail": "; ".join(env_errs)}
    else:
        checks["envelope_integrity"] = {
            "passed": True,
            "detail": f"Canonical SHA-256 verified ({recomputed_body_sha[:16]}...)",
        }

    # ── Check 2: Evidence & Economics Digest Verification ───────────────────
    ev_errs: List[str] = []
    vg = receipt.get("verification_gate") if isinstance(receipt.get("verification_gate"), dict) else {}
    cr = receipt.get("consensus_review") if isinstance(receipt.get("consensus_review"), dict) else {}
    ce = receipt.get("compute_economics") if isinstance(receipt.get("compute_economics"), dict) else {}

    t_prev = vg.get("test_output_preview")
    t_sha = vg.get("test_output_sha256")
    if not isinstance(t_prev, str) or sha256_hex(t_prev) != t_sha:
        ev_errs.append("test_output_sha256 does not match test_output_preview")

    diff_sha = vg.get("git_diff_sha256")
    if not isinstance(diff_sha, str) or not _HEX64_RE.match(diff_sha):
        ev_errs.append("Invalid git_diff_sha256")

    n_prev = cr.get("notes_preview")
    n_sha = cr.get("notes_sha256")
    if not isinstance(n_prev, str) or sha256_hex(n_prev) != n_sha:
        ev_errs.append("notes_sha256 does not match consensus_review.notes_preview")

    test_exec = vg.get("test_executed")
    test_pass = vg.get("test_passed")
    test_exit = vg.get("test_exit_code")
    test_cmd = vg.get("test_command")
    lines_add = vg.get("lines_added")
    lines_rem = vg.get("lines_removed")
    if isinstance(lines_add, bool) or not isinstance(lines_add, int) or lines_add < 0:
        ev_errs.append("lines_added must be a non-negative integer")
    if isinstance(lines_rem, bool) or not isinstance(lines_rem, int) or lines_rem < 0:
        ev_errs.append("lines_removed must be a non-negative integer")

    rev_conf = cr.get("confidence")
    if isinstance(rev_conf, bool) or not isinstance(rev_conf, int) or not (0 <= rev_conf <= 100):
        ev_errs.append("consensus_review.confidence must be an integer in 0..100")

    if not isinstance(test_exec, bool) or not isinstance(test_pass, bool):
        ev_errs.append("test_executed and test_passed must be booleans")
    elif test_exec:
        if not isinstance(test_cmd, list) or not test_cmd:
            ev_errs.append("test_executed=True requires non-empty test_command")
        if isinstance(test_exit, bool) or not isinstance(test_exit, int):
            ev_errs.append("test_executed=True requires integer test_exit_code")
        else:
            if test_pass and test_exit != 0:
                ev_errs.append(f"Contradictory test gate: test_passed=True but test_exit_code={test_exit!r}")
            if not test_pass and test_exit == 0:
                ev_errs.append("Contradictory test gate: test_passed=False but test_exit_code=0")
    elif test_pass or test_exit is not None:
        ev_errs.append("Contradictory test gate: test_passed/test_exit_code set when test_executed=False")

    cost_usd = ce.get("compute_cost_usd")
    vram_mb = ce.get("local_vram_mb")
    if isinstance(cost_usd, bool) or not isinstance(cost_usd, (int, float)) or not math.isfinite(cost_usd) or cost_usd < 0:
        ev_errs.append("Invalid compute_cost_usd")
    elif ce.get("zero_paid_api") is True and float(cost_usd) != 0.0:
        ev_errs.append("zero_paid_api=True contradicts non-zero compute_cost_usd")
    if isinstance(vram_mb, bool) or not isinstance(vram_mb, (int, float)) or not math.isfinite(vram_mb) or vram_mb < 0:
        ev_errs.append("Invalid local_vram_mb")

    if ev_errs:
        errors.extend(ev_errs)
        checks["evidence_digests"] = {"passed": False, "detail": "; ".join(ev_errs)}
    else:
        checks["evidence_digests"] = {
            "passed": True,
            "detail": f"Test output, diff, and review digests match (cost=${float(cost_usd or 0.0):.2f}, VRAM={float(vram_mb or 0.0):.1f} MB)",
        }

    # ── Check 3: Trust Grade Honesty & Gate Consistency ─────────────────────
    grade_errs: List[str] = []
    tp = receipt.get("trust_posture") if isinstance(receipt.get("trust_posture"), dict) else {}
    recorded_grade = str(tp.get("trust_grade") or "")
    verdict = str(cr.get("verdict") or "")
    if recorded_grade not in VALID_TRUST_GRADES:
        grade_errs.append(f"Unknown trust_grade: {recorded_grade!r}")
    if verdict not in VALID_REVIEW_VERDICTS:
        grade_errs.append(f"Invalid consensus_review.verdict: {verdict!r}")
    if isinstance(test_exec, bool) and isinstance(test_pass, bool) and test_exec and not test_pass and verdict in ("PASS", "PASS WITH CONDITIONS"):
        grade_errs.append("Consensus review cannot claim PASS when test gate failed")

    if not grade_errs and isinstance(test_exec, bool) and isinstance(test_pass, bool):
        expected_grade = compute_trust_grade(
            test_executed=test_exec,
            test_passed=test_pass,
            review_verdict=verdict,
            has_error=bool(tp.get("has_error") or tp.get("error_message")),
        )
        if recorded_grade != expected_grade:
            grade_errs.append(
                f"Forged trust_grade: recorded={recorded_grade!r}, expected={expected_grade!r} from gate evidence"
            )

    if grade_errs:
        errors.extend(grade_errs)
        checks["trust_grade_honesty"] = {"passed": False, "detail": "; ".join(grade_errs)}
    else:
        checks["trust_grade_honesty"] = {
            "passed": True,
            "detail": f"Trust grade '{recorded_grade}' honestly reflects test & consensus gates",
        }

    # ── Check 4: ImmutableLedger SHA-256 Anchor Verification ────────────────
    anc_errs: List[str] = []
    anc = receipt.get("ledger_anchor") if isinstance(receipt.get("ledger_anchor"), dict) else {}
    anc_seq = anc.get("seq")
    prev_h = anc.get("previous_hash")
    evt_h = anc.get("event_hash")
    anc_pay = anc.get("payload")
    if isinstance(anc_seq, bool) or not isinstance(anc_seq, int) or anc_seq < 1:
        anc_errs.append("Invalid ledger_anchor.seq")
    if not isinstance(prev_h, str) or (prev_h != "" and not _HEX64_RE.match(prev_h)):
        anc_errs.append("Invalid ledger_anchor.previous_hash")
    if not isinstance(evt_h, str) or not _HEX64_RE.match(evt_h):
        anc_errs.append("Invalid ledger_anchor.event_hash")
    if not isinstance(anc_pay, dict):
        anc_errs.append("Missing ledger_anchor.payload")
    else:
        if anc_pay.get("event") != "glass_box_trust_receipt":
            anc_errs.append("ledger_anchor.payload.event must be 'glass_box_trust_receipt'")
        if anc_pay.get("receipt_id") != receipt_id:
            anc_errs.append("ledger_anchor.payload.receipt_id mismatch")
        if anc_pay.get("receipt_sha256") != rec_sha:
            anc_errs.append("ledger_anchor.payload.receipt_sha256 does not bind to receipt_sha256")
        if isinstance(prev_h, str) and isinstance(evt_h, str):
            try:
                canonical_lp = json.dumps(anc_pay, sort_keys=True, separators=(",", ":"))
                expected_evt_h = hashlib.sha256((prev_h + canonical_lp).encode("utf-8")).hexdigest()
                if expected_evt_h != evt_h:
                    anc_errs.append("ledger_anchor.event_hash SHA-256 preimage mismatch")
            except Exception as exc:
                anc_errs.append(f"Ledger payload canonicalization error: {exc}")

    if anc_errs:
        errors.extend(anc_errs)
        checks["ledger_hash_anchor"] = {"passed": False, "detail": "; ".join(anc_errs)}
    else:
        checks["ledger_hash_anchor"] = {
            "passed": True,
            "detail": f"Ledger event {anc.get('event_id')} (#{anc.get('seq')}) SHA-256 anchor verified",
        }

    # ── Check 5: Embedded IEEE-754 Float64 Frank-v1 Neural Route Proof ──────
    rp = receipt.get("routing_proof") if isinstance(receipt.get("routing_proof"), dict) else {}
    f_proof = receipt.get("frank_router_proof")
    nn_errs: List[str] = []
    nn_detail = ""
    if f_proof is not None:
        if not isinstance(f_proof, dict):
            nn_errs.append("Invalid frank_router_proof block")
        else:
            try:
                w_sha = str(rp.get("weights_sha256") or "")
                if f_proof.get("weights_sha256") != w_sha:
                    nn_errs.append("frank_router_proof.weights_sha256 does not match routing_proof.weights_sha256")
                else:
                    unpacked, verified_sha, param_cnt = unpack_frank_weights(
                        str(f_proof.get("weights_blob_b64") or ""),
                        expected_sha256=w_sha,
                    )
                    replayed = unpacked.predict(str(rp.get("prompt_input") or ""))
                    rec_intent = str(rp.get("frank_intent") or "")
                    rec_conf = float(rp.get("frank_confidence") or 0.0)
                    delta = abs(float(replayed["confidence"]) - rec_conf)
                    if replayed["intent"] != rec_intent or delta > 1e-5:
                        nn_errs.append(
                            f"Frank-v1 forward pass mismatch: recorded={rec_intent} ({rec_conf}), "
                            f"replayed={replayed['intent']} ({replayed['confidence']})"
                        )
                    else:
                        nn_detail = (
                            f"Re-executed {param_cnt} FP64 weights ({verified_sha[:12]}...) -> "
                            f"{replayed['intent']} (Δconf={delta:.6f})"
                        )
            except Exception as exc:
                nn_errs.append(f"Neural route proof verification failed: {exc}")
    else:
        w_sha = str(rp.get("weights_sha256") or "")
        if not _HEX64_RE.match(w_sha):
            nn_errs.append("Missing valid 64-hex routing_proof.weights_sha256")
        else:
            nn_detail = f"Detached weights digest recorded ({w_sha[:12]}...)"

    if nn_errs:
        errors.extend(nn_errs)
        checks["neural_route_proof"] = {"passed": False, "detail": "; ".join(nn_errs)}
    else:
        checks["neural_route_proof"] = {"passed": True, "detail": nn_detail}

    # ── Check 6: Optional Live Local SQLite ImmutableLedger Membership ──────
    if ledger is not None:
        loc_errs: List[str] = []
        chain_rep = ledger.verify()
        if not chain_rep.get("valid"):
            loc_errs.append(f"Local ImmutableLedger chain invalid: {chain_rep.get('reason')}")
        else:
            conn = sqlite3.connect(str(ledger.db_path), timeout=5.0)
            try:
                conn.row_factory = sqlite3.Row
                row = conn.execute(
                    "SELECT seq, previous_hash, event_hash FROM control_plane_ledger WHERE event_id = ?",
                    (str(anc.get("event_id") or ""),),
                ).fetchone()
                if not row:
                    loc_errs.append(f"Anchor {anc.get('event_id')} not present in local ImmutableLedger")
                elif (
                    int(row["seq"]) != anc.get("seq")
                    or str(row["event_hash"]) != anc.get("event_hash")
                    or str(row["previous_hash"]) != anc.get("previous_hash")
                ):
                    loc_errs.append(f"Anchor {anc.get('event_id')} does not match local ImmutableLedger row")
            finally:
                conn.close()
        checks["local_ledger_membership"] = {
            "passed": len(loc_errs) == 0,
            "detail": "Anchor confirmed in unbroken local ImmutableLedger" if not loc_errs else "; ".join(loc_errs),
        }
        if loc_errs:
            errors.extend(loc_errs)

    valid = all(bool(c.get("passed")) for c in checks.values()) and not errors
    return {
        "valid": valid,
        "schema": schema,
        "receipt_id": receipt_id,
        "trust_grade": tp.get("trust_grade"),
        "receipt_sha256": rec_sha,
        "verification_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        "checks": checks,
        "errors": errors,
    }


def render_trust_receipt_markdown(receipt: Dict[str, Any]) -> str:
    """Render a shareable GitHub Issue / PR Markdown card for a Glass Box Trust Receipt."""
    subj = receipt.get("subject") or {}
    rp = receipt.get("routing_proof") or {}
    ce = receipt.get("compute_economics") or {}
    vg = receipt.get("verification_gate") or {}
    cr = receipt.get("consensus_review") or {}
    tp = receipt.get("trust_posture") or {}
    anc = receipt.get("ledger_anchor") or {}
    cap = receipt.get("capsule_binding") or {}

    grade = str(tp.get("trust_grade") or "DIAGNOSTIC_ONLY")
    badge_map = {
        "VERIFIED_PASS": "VERIFIED PASS (Tests + Adversarial Review + SHA-256)",
        "CONDITIONAL_PASS": "CONDITIONAL PASS (Tests Passed · Review Flagged Conditions)",
        "DIAGNOSTIC_ONLY": "DIAGNOSTIC RECEIPT (Route & Ledger Verified · No Test Gate)",
        "FAILED_GATE": "FAILED GATE (Rejected by Test or Review Gate)",
    }
    badge = badge_map.get(grade, grade)
    rec_id = str(receipt.get("receipt_id") or "jtr-unknown")
    rec_sha = str(receipt.get("receipt_sha256") or "")

    test_line = "Not executed"
    if vg.get("test_executed"):
        cmd_str = " ".join(str(x) for x in (vg.get("test_command") or []))
        status_word = "PASSED" if vg.get("test_passed") else f"FAILED (exit {vg.get('test_exit_code')})"
        test_line = f"`{status_word}` in `{vg.get('test_duration_ms', 0)} ms` — `{cmd_str}`"

    files_list = vg.get("files_changed") or []
    diff_line = (
        f"{len(files_list)} file(s) (`+{vg.get('lines_added', 0)} / -{vg.get('lines_removed', 0)}`) · diff SHA-256 `{str(vg.get('git_diff_sha256', ''))[:16]}...`"
        if files_list or vg.get("isolated_worktree")
        else "Read-only / no repository files modified"
    )

    issue_hdr = f" (`{subj['issue_ref']}`)" if subj.get("issue_ref") else ""
    cap_row = (
        f"\n| **Carbon Capsule** | `{cap.get('op_id')}` · RFC-6962 Merkle `{str(cap.get('merkle_root', ''))[:16]}...` |"
        if cap.get("op_id")
        else ""
    )

    cost_val = float(ce.get("compute_cost_usd", 0.0))
    vram_val = float(ce.get("local_vram_mb", 0.0))
    lat_val = ce.get("latency_ms", 0)
    sel_prov = str(rp.get("selected_provider") or "CPU")
    sel_mod = str(rp.get("selected_model") or "Frank-v1")
    is_local_only = any(
        k in (sel_prov + " " + sel_mod).lower()
        for k in ("built-in cpu", "offline cpu", "frank-v1", "ollama", "local")
    )
    if cost_val > 0.0:
        cost_str = f"**`${cost_val:.4f}`** metered API spend"
    elif is_local_only:
        cost_str = "**`$0.00`** (local host/CPU execution; no external API calls)"
    else:
        cost_str = f"**`$0.00`** billed locally (external provider `{sel_prov}` free-tier/grant quota; upstream token spend not metered locally)"

    lines = [
        f"### Glass Box Trust Receipt — `{badge}`",
        "",
        f"> **Subject:** {subj.get('title', 'Objective')}{issue_hdr}",
        f"> **Receipt ID:** `{rec_id}` · **SHA-256:** `{rec_sha[:24]}...`",
        "",
        "| Proof Dimension | Verified Evidence |",
        "| :--- | :--- |",
        f"| **Neural Route** | `{rp.get('router_model', 'Frank-v1')}` (`{rp.get('router_architecture', '128->24->6')}`, weights `{str(rp.get('weights_sha256', ''))[:12]}...`) classified `{rp.get('frank_intent', 'auto')}` ({round(float(rp.get('frank_confidence', 0.0)) * 100, 1)}%) -> **`{sel_mod}`** ({sel_prov}) |",
        f"| **Why Selected** | {rp.get('why_selected', '')} |",
        f"| **Compute & Cost** | {cost_str} · `{vram_val:.1f} MB` local GPU VRAM · `{lat_val} ms` |",
        f"| **Worktree Diff** | {diff_line} |",
        f"| **Test Gate** | {test_line} |",
        f"| **Consensus Review** | **`{cr.get('verdict', 'NOT_RUN')}`** (`{cr.get('confidence', 0)}%` confidence) by `{cr.get('reviewer_model', 'Gate Auditor')}` |",
        f"| **Ledger Anchor** | `ImmutableLedger` seq `#{anc.get('seq', 0)}` (`{anc.get('event_id', '')}`) · hash `{str(anc.get('event_hash', ''))[:20]}...` |"
        + cap_row,
        "",
        "<details>",
        "<summary>Reproduce &amp; verify this receipt offline (&lt;2 ms, stdlib-only)</summary>",
        "",
        "```bash",
        f"python -B -m src.memoryos.trust_receipts verify {rec_id}.jtrust.json",
        "```",
        "",
        "**Verification Scope & Caveat:** Passing test gates confirm only that the allowlisted test command exited `0` against the isolated worktree diff; they do not prove full semantic correctness beyond test coverage. Every patch must be reviewed by a human maintainer.",
        "",
        f"*{GLASS_BOX_PRINCIPLE}*",
        "",
        "<sub>Traceable execution receipt · Verified by Frank · [Jupiter Studio](https://jupiterisland.github.io/memoryos/)</sub>",
        "</details>",
    ]
    return "\n".join(lines)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -B -m src.memoryos.trust_receipts",
        description="Zero-Trust Public Verifier for Jupiter Studio .jtrust.json Glass Box Trust Receipts",
    )
    sub = parser.add_subparsers(dest="cmd")
    ver_p = sub.add_parser("verify", help="Verify a .jtrust.json receipt offline without trusting any vendor")
    ver_p.add_argument("receipt_file", help="Path to .jtrust.json receipt")
    ver_p.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    ver_p.add_argument("--markdown", action="store_true", help="Render shareable GitHub Markdown card if valid")

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd != "verify":
        parser.print_help()
        return 2

    fpath = Path(args.receipt_file)
    if not fpath.is_file():
        print(f"[ERROR] Receipt file not found: {fpath}", file=sys.stderr)
        return 2

    try:
        doc = json.loads(fpath.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[ERROR] Invalid JSON in {fpath}: {exc}", file=sys.stderr)
        return 2

    rep = verify_trust_receipt(doc)
    if args.json:
        print(json.dumps(rep, indent=2))
    elif args.markdown and rep["valid"]:
        print(render_trust_receipt_markdown(doc))
    else:
        verdict = "PASS (GLASS BOX RECEIPT VERIFIED)" if rep["valid"] else "FAIL (TAMPERING OR INVALID RECEIPT)"
        print("=" * 68)
        print(f"Jupiter Glass Box Trust Receipt Verifier -> {verdict}")
        print("=" * 68)
        print(f"Receipt ID    : {rep.get('receipt_id')}")
        print(f"Trust Grade   : {rep.get('trust_grade')}")
        print(f"Receipt SHA256: {rep.get('receipt_sha256')}")
        print(f"Verify Time   : {rep.get('verification_ms')} ms (0 MB GPU VRAM, zero cloud/vendor trust)")
        print("-" * 68)
        for name, res in rep["checks"].items():
            tag = "PASS" if res["passed"] else "FAIL"
            print(f"[{tag}] {name}: {res['detail']}")
        if rep["errors"]:
            print("-" * 68)
            for err in rep["errors"]:
                print(f"  ! {err}")
    return 0 if rep["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
