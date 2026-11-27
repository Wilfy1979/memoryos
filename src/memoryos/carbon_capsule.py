"""Carbon Vault — Sovereign Proof Capsules, Zero-Trust Neural Replay & Ledger-Enforced Gates.

Sets Jupiter Studio apart from black-box AI clients by making every run independently
verifiable and deterministically replayable by a third party without trusting the server:

  1. Sealed Per-Run Checkpoints & RFC-6962 Binary Merkle Tree:
     Every run seals immutable checkpoints (SEALED_INPUT -> SEALED_PLAN ->
     optional LEDGER_GATE_* / DRAIN_PAUSED / CHECKPOINT_RESUMED -> SEALED_OUTPUT),
     each cross-anchored into the SHA-256 `ImmutableLedger` (`control_plane_ledger`).
  2. Bit-Exact IEEE-754 Float64 Neural Router Proof (~12 KB zlib):
     Archives Frank-v1's 3,246 float64 weights by SHA-256 and embeds them inside exported
     `.jproof.json` capsules so any third party can re-execute the exact neural forward
     pass + `OperationsPlanner` hardware-guard decision from scratch in <2 ms on stdlib CPU.
  3. Human-in-the-Loop (HITL) Gates Enforced *Through* the Ledger:
     Gated runs halt before invoking any model or side-effect (`AWAITING_GATE`). Resumption
     queries and verifies `ImmutableLedger` directly — mutating SQLite run state without an
     unbroken SHA-256 `LEDGER_GATE_APPROVED` event bound to the sealed plan fails closed.
  4. Graceful Node Drain & Deterministic Checkpoint Resume:
     Entering Drain Mode safely checkpoints incoming runs (`PAUSED_DRAIN`) with their frozen
     hardware/provider plan and resumes them deterministically once drain is lifted.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import json
import math
import re
import sqlite3
import struct
import sys
import threading
import time
import uuid
import zlib
from contextlib import contextmanager
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

try:
    from src.memoryos.control_plane import ImmutableLedger
    from src.memoryos.frank import FRANK_INTENTS, FrankModel
    from src.memoryos.ops_console import OperationPlan, OperationsPlanner
except ImportError:
    from memoryos.control_plane import ImmutableLedger
    from memoryos.frank import FRANK_INTENTS, FrankModel
    from memoryos.ops_console import OperationPlan, OperationsPlanner


CAPSULE_SCHEMA = "jupiter.carbon.capsule.v1"
WEIGHTS_MAGIC = b"FRNK64V1"
MAX_WEIGHTS_RAW_BYTES = 262_144  # 256 KB decompression ceiling (Frank-v1 is ~26 KB raw)
MAX_WEIGHTS_B64_CHARS = 360_000
MAX_CHECKPOINTS_PER_RUN = 64

_OP_ID_RE = re.compile(r"^[A-Za-z0-9_.:-]{1,80}$")
_HEX64_RE = re.compile(r"^[0-9a-f]{64}$")
_REDACT_PATTERNS: Tuple[Tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"\bsk-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bgsk_[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bnvapi-[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bghp_[A-Za-z0-9_-]{16,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"\bAIza[0-9A-Za-z_-]{20,}\b"), "[REDACTED_KEY]"),
    (re.compile(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}", re.IGNORECASE), r"\1[REDACTED]"),
)


class CapsuleStage(str, Enum):
    SEALED_INPUT = "SEALED_INPUT"
    SEALED_PLAN = "SEALED_PLAN"
    LEDGER_GATE_OPENED = "LEDGER_GATE_OPENED"
    LEDGER_GATE_APPROVED = "LEDGER_GATE_APPROVED"
    LEDGER_GATE_REJECTED = "LEDGER_GATE_REJECTED"
    DRAIN_PAUSED = "DRAIN_PAUSED"
    CHECKPOINT_RESUMED = "CHECKPOINT_RESUMED"
    SEALED_OUTPUT = "SEALED_OUTPUT"


class CapsuleRunStatus(str, Enum):
    RUNNING = "RUNNING"
    AWAITING_GATE = "AWAITING_GATE"
    GATE_APPROVED = "GATE_APPROVED"
    GATE_REJECTED = "GATE_REJECTED"
    PAUSED_DRAIN = "PAUSED_DRAIN"
    COMPLETE = "COMPLETE"
    FAILED = "FAILED"


class CapsuleError(RuntimeError):
    """Base error for Carbon Capsule lifecycle or verification failures."""


class LedgerGateError(PermissionError):
    """Raised when a Ledger-Enforced HITL Gate blocks execution or detects ledger tampering."""


class CapsuleStateError(CapsuleError):
    """Raised on invalid state transitions (e.g., double resume or resuming while draining)."""


# =====================================================================
# 1. CANONICAL SERIALIZATION & RFC-6962 MERKLE TREE
# =====================================================================


_MAX_SAFE_JS_INT = (1 << 53) - 1  # 9007199254740991 (RFC-8785 JCS IEEE-754 integer boundary)


def _sanitize_utf8_text(val: Any) -> str:
    """Ensure clean UTF-8 text by replacing lone UTF-16 surrogates deterministically."""
    s = str(val or "")
    return s.encode("utf-8", errors="replace").decode("utf-8")


def _normalize_canonical_value(val: Any) -> Any:
    if val is None or isinstance(val, (bool, str)):
        return val
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        if not math.isfinite(val):
            raise ValueError("Non-finite float (NaN/Inf) is forbidden in canonical capsule JSON")
        if val == 0.0:
            return 0
        if val.is_integer() and abs(val) <= _MAX_SAFE_JS_INT:
            return int(val)
        return val
    if isinstance(val, (list, tuple)):
        return [_normalize_canonical_value(item) for item in val]
    if isinstance(val, dict):
        out: Dict[str, Any] = {}
        for k, v in val.items():
            if not isinstance(k, str):
                k = str(k)
            out[k] = _normalize_canonical_value(v)
        return out
    raise TypeError(f"Unsupported type in canonical capsule JSON: {type(val).__name__}")


def canonical_json(payload: Any) -> str:
    """Deterministic, RFC-8785 JCS integer-float-normalized, NaN-safe canonical JSON string."""
    normalized = _normalize_canonical_value(payload)
    return json.dumps(normalized, sort_keys=True, separators=(",", ":"), allow_nan=False)


def sha256_hex(data: bytes | str) -> str:
    raw = data.encode("utf-8", errors="surrogatepass") if isinstance(data, str) else data
    return hashlib.sha256(raw).hexdigest()


def compute_checkpoint_hash(
    *,
    op_id: str,
    step_index: int,
    stage: str,
    prev_checkpoint_hash: str,
    ledger_event_hash: str,
    payload: Dict[str, Any],
) -> str:
    """Collision-resistant checkpoint digest over canonical JSON preimage."""
    preimage = canonical_json(
        {
            "ledger_event_hash": ledger_event_hash,
            "op_id": op_id,
            "payload": payload,
            "prev_checkpoint_hash": prev_checkpoint_hash,
            "stage": stage,
            "step_index": step_index,
        }
    )
    return sha256_hex(preimage)


def _merkle_leaf(hex_digest: str) -> bytes:
    if not isinstance(hex_digest, str) or not _HEX64_RE.match(hex_digest):
        raise ValueError(f"Invalid 64-char hex leaf hash: {hex_digest!r}")
    return hashlib.sha256(b"\x00" + bytes.fromhex(hex_digest)).digest()


def _merkle_parent(left: bytes, right: bytes) -> bytes:
    return hashlib.sha256(b"\x01" + left + right).digest()


def compute_merkle_root(checkpoint_hashes: Sequence[str]) -> str:
    """RFC-6962 §2.1 domain-separated binary Merkle tree root (0x00 leaf / 0x01 node)."""
    if not checkpoint_hashes:
        return hashlib.sha256(b"JUPITER_EMPTY_MERKLE_V1").hexdigest()
    level = [_merkle_leaf(h) for h in checkpoint_hashes]
    while len(level) > 1:
        nxt: List[bytes] = []
        i = 0
        while i < len(level):
            if i + 1 < len(level):
                nxt.append(_merkle_parent(level[i], level[i + 1]))
                i += 2
            else:
                nxt.append(level[i])
                i += 1
        level = nxt
    return level[0].hex()


def compute_merkle_inclusion_proof(checkpoint_hashes: Sequence[str], leaf_index: int) -> List[Dict[str, str]]:
    """Build O(log N) RFC-6962 inclusion proof for `checkpoint_hashes[leaf_index]`."""
    n = len(checkpoint_hashes)
    if leaf_index < 0 or leaf_index >= n:
        raise IndexError(f"leaf_index {leaf_index} out of range for {n} leaves")
    level = [_merkle_leaf(h) for h in checkpoint_hashes]
    idx = leaf_index
    proof: List[Dict[str, str]] = []
    while len(level) > 1:
        if idx % 2 == 0:
            if idx + 1 < len(level):
                proof.append({"side": "right", "hash": level[idx + 1].hex()})
        else:
            proof.append({"side": "left", "hash": level[idx - 1].hex()})
        nxt: List[bytes] = []
        i = 0
        while i < len(level):
            if i + 1 < len(level):
                nxt.append(_merkle_parent(level[i], level[i + 1]))
                i += 2
            else:
                nxt.append(level[i])
                i += 1
        idx //= 2
        level = nxt
    return proof


def verify_merkle_inclusion_proof(
    leaf_hash: str,
    proof: Sequence[Dict[str, str]],
    expected_root: str,
    *,
    leaf_index: Optional[int] = None,
    total_leaves: Optional[int] = None,
) -> bool:
    """Verify an RFC-6962 inclusion proof against `expected_root` (with optional positional binding)."""
    if not isinstance(expected_root, str) or not _HEX64_RE.match(expected_root):
        return False
    try:
        cur = _merkle_leaf(leaf_hash)
    except ValueError:
        return False
    if not isinstance(proof, (list, tuple)) or len(proof) > 32:
        return False

    if leaf_index is not None and total_leaves is not None:
        if leaf_index < 0 or total_leaves <= 0 or leaf_index >= total_leaves:
            return False
        idx = leaf_index
        level_len = total_leaves
        pos = 0
        while level_len > 1:
            if idx % 2 == 0:
                if idx + 1 < level_len:
                    if pos >= len(proof) or not isinstance(proof[pos], dict):
                        return False
                    step = proof[pos]
                    pos += 1
                    sib_hex = step.get("hash")
                    if step.get("side") != "right" or not isinstance(sib_hex, str) or not _HEX64_RE.match(sib_hex):
                        return False
                    cur = _merkle_parent(cur, bytes.fromhex(sib_hex))
            else:
                if pos >= len(proof) or not isinstance(proof[pos], dict):
                    return False
                step = proof[pos]
                pos += 1
                sib_hex = step.get("hash")
                if step.get("side") != "left" or not isinstance(sib_hex, str) or not _HEX64_RE.match(sib_hex):
                    return False
                cur = _merkle_parent(bytes.fromhex(sib_hex), cur)
            idx //= 2
            level_len = (level_len + 1) // 2
        return pos == len(proof) and cur.hex() == expected_root

    for step in proof:
        if not isinstance(step, dict):
            return False
        side = step.get("side")
        sib_hex = step.get("hash")
        if side not in ("left", "right") or not isinstance(sib_hex, str) or not _HEX64_RE.match(sib_hex):
            return False
        sib = bytes.fromhex(sib_hex)
        cur = _merkle_parent(sib, cur) if side == "left" else _merkle_parent(cur, sib)
    return cur.hex() == expected_root


# =====================================================================
# 2. BIT-EXACT IEEE-754 FLOAT64 FRANK-V1 WEIGHT CODEC
# =====================================================================


def pack_frank_weights(model: FrankModel) -> Dict[str, Any]:
    """Serialize Frank-v1 float64 weights losslessly into a zlib+base64 proof blob."""
    header = {
        "hidden_dim": int(model.hidden_dim),
        "in_dim": int(model.in_dim),
        "intents": [str(x) for x in model.intents],
        "model_name": str(model.model_name),
        "out_dim": int(model.out_dim),
        "version": str(model.version),
    }
    hdr_bytes = canonical_json(header).encode("utf-8")
    flat: List[float] = []
    for row in model.w1:
        flat.extend(float(v) for v in row)
    flat.extend(float(v) for v in model.b1)
    for row in model.w2:
        flat.extend(float(v) for v in row)
    flat.extend(float(v) for v in model.b2)

    if not all(math.isfinite(v) for v in flat):
        raise ValueError("FrankModel contains non-finite weights")

    raw_frame = (
        WEIGHTS_MAGIC
        + struct.pack("<I", len(hdr_bytes))
        + hdr_bytes
        + struct.pack(f"<{len(flat)}d", *flat)
    )
    weights_sha256 = sha256_hex(raw_frame)
    compressed = zlib.compress(raw_frame, level=9)
    blob_b64 = base64.b64encode(compressed).decode("ascii")
    return {
        "model_name": header["model_name"],
        "version": header["version"],
        "param_count": len(flat),
        "encoding": "frnk64v1+zlib+base64",
        "weights_sha256": weights_sha256,
        "weights_blob_b64": blob_b64,
    }


def unpack_frank_weights(blob_b64: str, expected_sha256: Optional[str] = None) -> Tuple[FrankModel, str, int]:
    """Safely inflate and reconstruct an exact in-memory FrankModel (bomb-safe, NaN-safe)."""
    if not isinstance(blob_b64, str) or not blob_b64 or len(blob_b64) > MAX_WEIGHTS_B64_CHARS:
        raise ValueError("Invalid or oversized weights_blob_b64")
    try:
        compressed = base64.b64decode(blob_b64.encode("ascii"), validate=True)
    except Exception as exc:
        raise ValueError(f"Malformed base64 in weights_blob_b64: {exc}") from exc

    decomp = zlib.decompressobj()
    try:
        raw = decomp.decompress(compressed, MAX_WEIGHTS_RAW_BYTES + 1)
        if decomp.unconsumed_tail or len(raw) > MAX_WEIGHTS_RAW_BYTES:
            raise ValueError("Decompressed weights exceed 256 KB safety ceiling")
        raw += decomp.flush(MAX_WEIGHTS_RAW_BYTES + 1 - len(raw))
    except zlib.error as exc:
        raise ValueError(f"Corrupt zlib stream in weights_blob_b64: {exc}") from exc

    if len(raw) > MAX_WEIGHTS_RAW_BYTES or len(raw) < 16:
        raise ValueError("Invalid decompressed weight frame length")

    actual_sha256 = sha256_hex(raw)
    if expected_sha256 is not None and actual_sha256 != str(expected_sha256):
        raise ValueError(f"Frank weights SHA-256 mismatch (expected {expected_sha256}, got {actual_sha256})")

    if raw[:8] != WEIGHTS_MAGIC:
        raise ValueError("Unknown weight frame magic header")

    (hdr_len,) = struct.unpack("<I", raw[8:12])
    if hdr_len <= 0 or hdr_len > 8192 or 12 + hdr_len > len(raw):
        raise ValueError("Invalid weight frame header length")

    try:
        header = json.loads(raw[12 : 12 + hdr_len].decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"Malformed weight frame header JSON: {exc}") from exc

    if not isinstance(header, dict):
        raise ValueError("Weight header must be a JSON object")

    in_dim = header.get("in_dim")
    hidden_dim = header.get("hidden_dim")
    out_dim = header.get("out_dim")
    intents = header.get("intents")
    if (
        isinstance(in_dim, bool)
        or isinstance(hidden_dim, bool)
        or isinstance(out_dim, bool)
        or not isinstance(in_dim, int)
        or not isinstance(hidden_dim, int)
        or not isinstance(out_dim, int)
        or not (1 <= in_dim <= 512 and 1 <= hidden_dim <= 128 and 1 <= out_dim <= 32)
    ):
        raise ValueError("Weight dimensions out of allowed safety bounds")

    if not isinstance(intents, list) or len(intents) != out_dim or not all(isinstance(s, str) and s for s in intents):
        raise ValueError("Weight intents list does not match out_dim")

    total_params = hidden_dim * in_dim + hidden_dim + out_dim * hidden_dim + out_dim
    expected_bytes = 12 + hdr_len + 8 * total_params
    if len(raw) != expected_bytes:
        raise ValueError(f"Weight payload byte count mismatch (expected {expected_bytes}, got {len(raw)})")

    floats = struct.unpack(f"<{total_params}d", raw[12 + hdr_len :])
    if not all(math.isfinite(v) for v in floats):
        raise ValueError("Unpacked weights contain NaN or Infinity")

    pos = 0
    w1: List[List[float]] = []
    for _ in range(hidden_dim):
        w1.append(list(floats[pos : pos + in_dim]))
        pos += in_dim
    b1 = list(floats[pos : pos + hidden_dim])
    pos += hidden_dim
    w2: List[List[float]] = []
    for _ in range(out_dim):
        w2.append(list(floats[pos : pos + hidden_dim]))
        pos += hidden_dim
    b2 = list(floats[pos : pos + out_dim])

    model = FrankModel(
        w1=w1,
        b1=b1,
        w2=w2,
        b2=b2,
        intents=intents,
        model_name=str(header.get("model_name") or "Frank-v1")[:64],
        version=str(header.get("version") or "1.0.0")[:32],
    )
    return model, actual_sha256, total_params


# =====================================================================
# 3. SNAPSHOT SANITIZATION (DETERMINISTIC INPUT EQUIVALENCE)
# =====================================================================


def _redact_text(text: str, max_len: int = 4000) -> str:
    out = _sanitize_utf8_text(text)[:max_len]
    for pat, repl in _REDACT_PATTERNS:
        out = pat.sub(repl, out)
    return out


def sanitize_gpu_snapshot(gpu_profile: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    g = gpu_profile if isinstance(gpu_profile, dict) else {}

    def _safe_int(val: Any) -> int:
        if isinstance(val, bool):
            return 0
        try:
            return max(0, int(val or 0))
        except (TypeError, ValueError):
            return 0

    def _safe_float(val: Any) -> float:
        if isinstance(val, bool):
            return 0.0
        try:
            f = float(val or 0.0)
            return round(f, 2) if math.isfinite(f) else 0.0
        except (TypeError, ValueError):
            return 0.0

    temp_raw = g.get("temperature_c")
    temp_val: Optional[float] = None
    if isinstance(temp_raw, (int, float)) and not isinstance(temp_raw, bool) and math.isfinite(float(temp_raw)):
        temp_val = round(float(temp_raw), 2)

    return {
        "vendor": _sanitize_utf8_text(g.get("vendor") or "cpu_fallback")[:48],
        "device_name": _sanitize_utf8_text(g.get("device_name") or "Host CPU")[:96],
        "total_vram_mb": _safe_int(g.get("total_vram_mb")),
        "free_vram_mb": _safe_int(g.get("free_vram_mb")),
        "utilization_pct": _safe_float(g.get("utilization_pct")),
        "temperature_c": temp_val,
    }


def sanitize_providers_snapshot(models_info: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    m = models_info if isinstance(models_info, dict) else {}
    raw_provs = m.get("providers") if isinstance(m.get("providers"), dict) else {}
    providers: Dict[str, Dict[str, bool]] = {}
    for k in sorted(raw_provs.keys()):
        info = raw_provs[k]
        ready = bool(info.get("ready")) if isinstance(info, dict) else False
        providers[_sanitize_utf8_text(k)[:40]] = {"ready": ready}

    def _clean_list(key: str) -> List[str]:
        val = m.get(key)
        if not isinstance(val, list):
            return []
        return [_sanitize_utf8_text(item)[:120] for item in val[:40] if isinstance(item, str) and item.strip()]

    return {
        "providers": providers,
        "ollama_installed": _clean_list("ollama_installed"),
        "lemonade_installed": _clean_list("lemonade_installed"),
        "vllm_installed": _clean_list("vllm_installed"),
    }


def sanitize_vault_facts_snapshot(vault_facts: Optional[Sequence[Dict[str, Any]]]) -> List[Dict[str, str]]:
    if not vault_facts:
        return []
    cleaned: List[Dict[str, str]] = []
    for item in list(vault_facts)[:10]:
        if not isinstance(item, dict):
            continue
        cleaned.append(
            {
                "topic": _redact_text(str(item.get("topic") or ""), max_len=120),
                "content": _redact_text(str(item.get("content") or ""), max_len=300),
                "tags": _redact_text(str(item.get("tags") or ""), max_len=120),
            }
        )
    return cleaned


# =====================================================================
# 4. CAPSULE ENGINE (SQLITE WAL + IMMUTABLE LEDGER GATE ENFORCEMENT)
# =====================================================================


def is_valid_op_id(op_id: Any) -> bool:
    return isinstance(op_id, str) and bool(_OP_ID_RE.match(op_id))


_CAPSULE_PATH_LOCKS: Dict[str, threading.RLock] = {}
_CAPSULE_PATH_LOCKS_GUARD = threading.Lock()


def _get_capsule_path_lock(db_path: Path) -> threading.RLock:
    key = str(Path(db_path).resolve())
    with _CAPSULE_PATH_LOCKS_GUARD:
        lk = _CAPSULE_PATH_LOCKS.get(key)
        if lk is None:
            lk = threading.RLock()
            _CAPSULE_PATH_LOCKS[key] = lk
        return lk


class CapsuleEngine:
    """Manages per-run sealed checkpoints, Ledger-Enforced HITL Gates, Drain/Resume, and export."""

    def __init__(self, db_path: Path, ledger: Optional[ImmutableLedger] = None):
        self.db_path = Path(db_path)
        self.ledger = ledger if ledger is not None else ImmutableLedger(self.db_path)
        self._shares_ledger_db = self.ledger.db_path.resolve() == self.db_path.resolve()
        self._lock = _get_capsule_path_lock(self.db_path)
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        conn = sqlite3.connect(str(self.db_path), timeout=30.0)
        try:
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA journal_mode=WAL")
            conn.execute("PRAGMA busy_timeout=30000")
            with conn:
                yield conn
        finally:
            conn.close()

    @contextmanager
    def _write_tx(self) -> Iterator[sqlite3.Connection]:
        """Cross-process serialized WAL write transaction (`BEGIN IMMEDIATE`)."""
        conn: Optional[sqlite3.Connection] = None
        for attempt in range(15):
            c = sqlite3.connect(str(self.db_path), timeout=30.0, isolation_level=None)
            c.row_factory = sqlite3.Row
            try:
                c.execute("PRAGMA journal_mode=WAL")
                c.execute("PRAGMA busy_timeout=30000")
                c.execute("BEGIN IMMEDIATE")
                conn = c
                break
            except sqlite3.OperationalError as exc:
                c.close()
                if attempt < 14 and ("locked" in str(exc).lower() or "busy" in str(exc).lower()):
                    time.sleep(0.015 * (attempt + 1))
                    continue
                raise
        assert conn is not None
        try:
            yield conn
            conn.execute("COMMIT")
        except BaseException:
            try:
                conn.execute("ROLLBACK")
            except sqlite3.Error:
                pass
            raise
        finally:
            conn.close()

    def _init_schema(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            with self._write_tx() as conn:
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS capsule_weight_blobs (
                        weights_sha256 TEXT PRIMARY KEY,
                        model_name TEXT NOT NULL,
                        version TEXT NOT NULL,
                        param_count INTEGER NOT NULL,
                        blob_b64 TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS capsule_runs (
                        op_id TEXT PRIMARY KEY,
                        created_at TEXT NOT NULL,
                        updated_at TEXT NOT NULL,
                        objective TEXT NOT NULL,
                        requested_target TEXT NOT NULL,
                        mode TEXT NOT NULL,
                        prefer_local INTEGER NOT NULL DEFAULT 0,
                        require_gate INTEGER NOT NULL DEFAULT 0,
                        gate_id TEXT NOT NULL DEFAULT '',
                        status TEXT NOT NULL,
                        merkle_root TEXT NOT NULL DEFAULT '',
                        checkpoint_count INTEGER NOT NULL DEFAULT 0,
                        primary_target TEXT NOT NULL DEFAULT '',
                        executed_target TEXT NOT NULL DEFAULT '',
                        frank_intent TEXT NOT NULL DEFAULT '',
                        frank_confidence REAL NOT NULL DEFAULT 0.0,
                        frank_weights_sha256 TEXT NOT NULL DEFAULT '',
                        session_id TEXT NOT NULL DEFAULT '',
                        latency_ms REAL NOT NULL DEFAULT 0.0,
                        output_preview TEXT NOT NULL DEFAULT ''
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS capsule_checkpoints (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        op_id TEXT NOT NULL,
                        step_index INTEGER NOT NULL,
                        checkpoint_id TEXT NOT NULL UNIQUE,
                        stage TEXT NOT NULL,
                        created_at TEXT NOT NULL,
                        prev_checkpoint_hash TEXT NOT NULL,
                        ledger_seq INTEGER NOT NULL,
                        ledger_event_id TEXT NOT NULL,
                        ledger_prev_hash TEXT NOT NULL,
                        ledger_payload_json TEXT NOT NULL,
                        ledger_event_hash TEXT NOT NULL,
                        payload_json TEXT NOT NULL,
                        checkpoint_hash TEXT NOT NULL,
                        UNIQUE(op_id, step_index)
                    )
                    """
                )
                conn.execute(
                    """
                    CREATE TABLE IF NOT EXISTS capsule_runtime_state (
                        state_key TEXT PRIMARY KEY,
                        value_json TEXT NOT NULL,
                        updated_at TEXT NOT NULL
                    )
                    """
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_capsule_runs_status ON capsule_runs(status, updated_at DESC)"
                )
                conn.execute(
                    "CREATE INDEX IF NOT EXISTS idx_capsule_chk_op ON capsule_checkpoints(op_id, step_index ASC)"
                )

    # ── Drain Mode ──────────────────────────────────────────────────────

    @staticmethod
    def _read_drain_mode_on_conn(conn: sqlite3.Connection) -> Dict[str, Any]:
        row = conn.execute(
            "SELECT value_json, updated_at FROM capsule_runtime_state WHERE state_key = 'drain'"
        ).fetchone()
        if not row:
            return {"draining": False, "reason": "", "updated_at": ""}
        try:
            data = json.loads(str(row["value_json"]))
        except Exception:
            data = {}
        return {
            "draining": bool(data.get("draining", False)),
            "reason": str(data.get("reason") or ""),
            "actor": str(data.get("actor") or "operator"),
            "updated_at": str(row["updated_at"]),
        }

    def get_drain_mode(self) -> Dict[str, Any]:
        with self._lock:
            with self._connect() as conn:
                return self._read_drain_mode_on_conn(conn)

    def set_drain_mode(self, draining: bool, *, reason: str = "", actor: str = "operator") -> Dict[str, Any]:
        if not isinstance(draining, bool):
            raise ValueError("'draining' must be a boolean")
        clean_reason = _redact_text(str(reason or "").strip(), max_len=240)
        clean_actor = _sanitize_utf8_text(actor or "operator").strip()[:64] or "operator"
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._lock:
            with self._write_tx() as conn:
                ledger_evt = self.ledger.append(
                    {
                        "actor": clean_actor,
                        "draining": draining,
                        "event": "control_plane_drain_mode",
                        "reason": clean_reason,
                    },
                    _conn=conn if self._shares_ledger_db else None,
                )
                val_json = canonical_json(
                    {
                        "actor": clean_actor,
                        "draining": draining,
                        "ledger_event_hash": ledger_evt["event_hash"],
                        "reason": clean_reason,
                    }
                )
                conn.execute(
                    """
                    INSERT INTO capsule_runtime_state (state_key, value_json, updated_at)
                    VALUES ('drain', ?, ?)
                    ON CONFLICT(state_key) DO UPDATE SET
                        value_json = excluded.value_json,
                        updated_at = excluded.updated_at
                    """,
                    (val_json, now_iso),
                )
            return {
                "draining": draining,
                "reason": clean_reason,
                "actor": clean_actor,
                "updated_at": now_iso,
                "ledger_event_hash": ledger_evt["event_hash"],
            }

    # ── Weight Archival ─────────────────────────────────────────────────

    def archive_frank_weights(self, model: FrankModel) -> Dict[str, Any]:
        packed = pack_frank_weights(model)
        now_iso = datetime.now(timezone.utc).isoformat()
        with self._lock:
            with self._write_tx() as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO capsule_weight_blobs
                    (weights_sha256, model_name, version, param_count, blob_b64, created_at)
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        packed["weights_sha256"],
                        packed["model_name"],
                        packed["version"],
                        packed["param_count"],
                        packed["weights_blob_b64"],
                        now_iso,
                    ),
                )
        return packed

    # ── Internal Checkpoint Appender ────────────────────────────────────

    def _append_checkpoint_locked(
        self,
        conn: sqlite3.Connection,
        *,
        op_id: str,
        stage: CapsuleStage,
        payload: Dict[str, Any],
        extra_ledger_fields: Optional[Dict[str, Any]] = None,
    ) -> Tuple[Dict[str, Any], str, int]:
        rows = conn.execute(
            "SELECT step_index, checkpoint_hash FROM capsule_checkpoints WHERE op_id = ? ORDER BY step_index ASC",
            (op_id,),
        ).fetchall()
        if len(rows) >= MAX_CHECKPOINTS_PER_RUN:
            raise CapsuleError(f"Maximum checkpoints ({MAX_CHECKPOINTS_PER_RUN}) exceeded for {op_id}")

        step_index = len(rows)
        prev_chk_hash = str(rows[-1]["checkpoint_hash"]) if rows else ""
        norm_payload = json.loads(canonical_json(payload))
        payload_canon = canonical_json(norm_payload)
        payload_sha256 = sha256_hex(payload_canon)
        checkpoint_id = f"chk-{uuid.uuid4().hex[:14]}"

        ledger_payload: Dict[str, Any] = {
            "checkpoint_id": checkpoint_id,
            "checkpoint_payload_sha256": payload_sha256,
            "event": "capsule_checkpoint",
            "op_id": op_id,
            "prev_checkpoint_hash": prev_chk_hash,
            "stage": stage.value,
            "step_index": step_index,
        }
        if extra_ledger_fields:
            for k, v in extra_ledger_fields.items():
                if k not in ledger_payload:
                    ledger_payload[k] = _normalize_canonical_value(v)

        ledger_entry = self.ledger.append(
            ledger_payload,
            _conn=conn if self._shares_ledger_db else None,
        )
        ledger_seq = int(ledger_entry.get("seq") or 0)
        if ledger_seq <= 0 and self._shares_ledger_db:
            seq_row = conn.execute(
                "SELECT seq FROM control_plane_ledger WHERE event_id = ?",
                (ledger_entry["event_id"],),
            ).fetchone()
            ledger_seq = int(seq_row["seq"]) if seq_row else 0

        chk_hash = compute_checkpoint_hash(
            op_id=op_id,
            step_index=step_index,
            stage=stage.value,
            prev_checkpoint_hash=prev_chk_hash,
            ledger_event_hash=ledger_entry["event_hash"],
            payload=norm_payload,
        )
        now_iso = datetime.now(timezone.utc).isoformat()
        conn.execute(
            """
            INSERT INTO capsule_checkpoints
            (op_id, step_index, checkpoint_id, stage, created_at, prev_checkpoint_hash,
             ledger_seq, ledger_event_id, ledger_prev_hash, ledger_payload_json,
             ledger_event_hash, payload_json, checkpoint_hash)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                op_id,
                step_index,
                checkpoint_id,
                stage.value,
                now_iso,
                prev_chk_hash,
                ledger_seq,
                ledger_entry["event_id"],
                ledger_entry["previous_hash"],
                canonical_json(ledger_payload),
                ledger_entry["event_hash"],
                payload_canon,
                chk_hash,
            ),
        )
        all_hashes = [str(r["checkpoint_hash"]) for r in rows] + [chk_hash]
        merkle_root = compute_merkle_root(all_hashes)
        return (
            {
                "step_index": step_index,
                "checkpoint_id": checkpoint_id,
                "stage": stage.value,
                "created_at": now_iso,
                "prev_checkpoint_hash": prev_chk_hash,
                "checkpoint_hash": chk_hash,
                "ledger_seq": ledger_seq,
                "ledger_event_id": ledger_entry["event_id"],
                "ledger_event_hash": ledger_entry["event_hash"],
                "payload": norm_payload,
            },
            merkle_root,
            len(all_hashes),
        )

    @staticmethod
    def _fetch_ledger_op_checkpoints_on_conn(
        conn: sqlite3.Connection,
        op_id: str,
    ) -> List[Tuple[int, str, str, Dict[str, Any]]]:
        """Return all `(seq, event_id, event_hash, payload)` ledger events for `op_id` in seq order."""
        rows = conn.execute(
            "SELECT seq, event_id, payload_json, event_hash FROM control_plane_ledger ORDER BY seq ASC"
        ).fetchall()
        matched: List[Tuple[int, str, str, Dict[str, Any]]] = []
        for lr in rows:
            lp = json.loads(str(lr["payload_json"]))
            if isinstance(lp, dict) and lp.get("event") == "capsule_checkpoint" and lp.get("op_id") == op_id:
                matched.append((int(lr["seq"]), str(lr["event_id"]), str(lr["event_hash"]), lp))
        return matched

    # ── Run Lifecycle ───────────────────────────────────────────────────

    def begin_run(
        self,
        objective: str,
        *,
        frank_model: FrankModel,
        requested_target: str = "auto:d3",
        prefer_local: bool = False,
        require_gate: bool = False,
        honor_drain: bool = True,
        gpu_profile: Optional[Dict[str, Any]] = None,
        models_info: Optional[Dict[str, Any]] = None,
        vault_facts: Optional[Sequence[Dict[str, Any]]] = None,
        op_id: Optional[str] = None,
        session_id: str = "",
    ) -> Dict[str, Any]:
        """Seal SEALED_INPUT + SEALED_PLAN and enforce Ledger Gate or Drain pause if active."""
        clean_obj = _sanitize_utf8_text(objective).strip()
        if not clean_obj:
            raise ValueError("Objective cannot be empty")
        if len(clean_obj) > 32_000:
            clean_obj = clean_obj[:32_000]

        clean_target = _sanitize_utf8_text(requested_target or "auto:d3").strip()[:120] or "auto:d3"
        if op_id is not None and not is_valid_op_id(op_id):
            raise ValueError(f"Invalid op_id format: {op_id!r}")

        weights_info = self.archive_frank_weights(frank_model)
        frank_pred = frank_model.predict(clean_obj)
        gpu_snap = sanitize_gpu_snapshot(gpu_profile)
        prov_snap = sanitize_providers_snapshot(models_info)
        vault_snap = sanitize_vault_facts_snapshot(vault_facts)

        mode = "auto_plan" if clean_target == "auto:d3" else "manual_override"
        if mode == "auto_plan":
            plan = OperationsPlanner.plan_objective(
                clean_obj,
                gpu_profile=gpu_snap,
                models_info=prov_snap,
                frank_prediction=frank_pred,
                prefer_local=bool(prefer_local),
                vault_facts=vault_snap,
            )
            if op_id:
                plan.op_id = op_id
        else:
            actual_op_id = op_id or f"op-{uuid.uuid4().hex[:10]}"
            online_cnt = sum(
                1 for k, v in prov_snap["providers"].items() if k != "auto" and v.get("ready")
            )
            plan = OperationPlan(
                op_id=actual_op_id,
                objective=clean_obj,
                intent="manual_override",
                intent_confidence=1.0,
                primary_target=clean_target,
                primary_tier="manual_override",
                fallback_chain=[],
                preflight_actions=[],
                hardware_guard="manual_override",
                local_vram_free_mb=gpu_snap["free_vram_mb"],
                local_vram_total_mb=gpu_snap["total_vram_mb"],
                resources_online=online_cnt,
                rationale=f"Direct operator resource target: {clean_target}",
            )

        sealed_input_payload: Dict[str, Any] = {
            "frank_model_name": weights_info["model_name"],
            "frank_model_version": weights_info["version"],
            "frank_param_count": weights_info["param_count"],
            "frank_prediction": {
                "confidence": float(frank_pred["confidence"]),
                "intent": str(frank_pred["intent"]),
                "probs": {str(k): float(v) for k, v in (frank_pred.get("probs") or {}).items()},
            },
            "frank_weights_sha256": weights_info["weights_sha256"],
            "gpu_snapshot": gpu_snap,
            "mode": mode,
            "objective": clean_obj,
            "objective_sha256": sha256_hex(clean_obj),
            "prefer_local": bool(prefer_local),
            "providers_snapshot": prov_snap,
            "requested_target": clean_target,
            "require_gate": bool(require_gate),
            "vault_facts_snapshot": vault_snap,
        }

        sealed_plan_payload: Dict[str, Any] = {
            **plan.to_dict(),
            "mode": mode,
            "require_gate": bool(require_gate),
        }

        with self._lock:
            now_iso = datetime.now(timezone.utc).isoformat()
            gate_id = ""
            status = CapsuleRunStatus.RUNNING

            with self._write_tx() as conn:
                drain_state = (
                    self._read_drain_mode_on_conn(conn) if honor_drain else {"draining": False, "reason": ""}
                )
                existing = conn.execute("SELECT op_id FROM capsule_runs WHERE op_id = ?", (plan.op_id,)).fetchone()
                if existing:
                    raise CapsuleStateError(f"Duplicate op_id '{plan.op_id}'")

                chk0, merkle_root, chk_count = self._append_checkpoint_locked(
                    conn,
                    op_id=plan.op_id,
                    stage=CapsuleStage.SEALED_INPUT,
                    payload=sealed_input_payload,
                )
                chk1, merkle_root, chk_count = self._append_checkpoint_locked(
                    conn,
                    op_id=plan.op_id,
                    stage=CapsuleStage.SEALED_PLAN,
                    payload=sealed_plan_payload,
                )

                pause_reason = ""
                if require_gate:
                    gate_id = f"gate-{uuid.uuid4().hex[:16]}"
                    status = CapsuleRunStatus.AWAITING_GATE
                    pause_reason = "AWAITING_GATE"
                    _, merkle_root, chk_count = self._append_checkpoint_locked(
                        conn,
                        op_id=plan.op_id,
                        stage=CapsuleStage.LEDGER_GATE_OPENED,
                        payload={
                            "gate_id": gate_id,
                            "hardware_guard": plan.hardware_guard,
                            "input_checkpoint_hash": chk0["checkpoint_hash"],
                            "intent": plan.intent,
                            "plan_checkpoint_hash": chk1["checkpoint_hash"],
                            "primary_target": plan.primary_target,
                        },
                        extra_ledger_fields={
                            "gate_id": gate_id,
                            "plan_checkpoint_hash": chk1["checkpoint_hash"],
                        },
                    )
                elif honor_drain and drain_state.get("draining"):
                    status = CapsuleRunStatus.PAUSED_DRAIN
                    pause_reason = "PAUSED_DRAIN"
                    _, merkle_root, chk_count = self._append_checkpoint_locked(
                        conn,
                        op_id=plan.op_id,
                        stage=CapsuleStage.DRAIN_PAUSED,
                        payload={
                            "drain_reason": str(drain_state.get("reason") or "Node draining"),
                            "plan_checkpoint_hash": chk1["checkpoint_hash"],
                            "primary_target": plan.primary_target,
                        },
                    )

                conn.execute(
                    """
                    INSERT INTO capsule_runs
                    (op_id, created_at, updated_at, objective, requested_target, mode,
                     prefer_local, require_gate, gate_id, status, merkle_root, checkpoint_count,
                     primary_target, executed_target, frank_intent, frank_confidence,
                     frank_weights_sha256, session_id, latency_ms, output_preview)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0.0, '')
                    """,
                    (
                        plan.op_id,
                        now_iso,
                        now_iso,
                        clean_obj[:4000],
                        clean_target,
                        mode,
                        1 if prefer_local else 0,
                        1 if require_gate else 0,
                        gate_id,
                        status.value,
                        merkle_root,
                        chk_count,
                        plan.primary_target,
                        "",
                        str(frank_pred["intent"]),
                        float(frank_pred["confidence"]),
                        weights_info["weights_sha256"],
                        _sanitize_utf8_text(session_id)[:64],
                    ),
                )

            return {
                "op_id": plan.op_id,
                "paused": status in (CapsuleRunStatus.AWAITING_GATE, CapsuleRunStatus.PAUSED_DRAIN),
                "pause_reason": pause_reason,
                "status": status.value,
                "gate_id": gate_id,
                "merkle_root": merkle_root,
                "checkpoint_count": chk_count,
                "plan": plan,
                "frank_prediction": frank_pred,
                "frank_weights_sha256": weights_info["weights_sha256"],
            }

    def decide_gate(
        self,
        op_id: str,
        decision: str,
        *,
        gate_id: Optional[str] = None,
        reason: str = "",
        actor: str = "operator",
    ) -> Dict[str, Any]:
        """Record an immutable APPROVED or REJECTED human-in-the-loop gate decision in the ledger."""
        if not is_valid_op_id(op_id):
            raise ValueError(f"Invalid op_id: {op_id!r}")
        norm = str(decision or "").strip().upper()
        if norm not in ("APPROVED", "REJECTED"):
            raise ValueError("Gate decision must be 'APPROVED' or 'REJECTED'")

        clean_reason = _redact_text(str(reason or "").strip(), max_len=500)
        clean_actor = _sanitize_utf8_text(actor or "operator").strip()[:64] or "operator"

        with self._lock:
            with self._write_tx() as conn:
                ledger_check = self.ledger.verify(_conn=conn if self._shares_ledger_db else None)
                if not ledger_check.get("valid"):
                    raise LedgerGateError(
                        f"Refusing gate decision: ImmutableLedger integrity failed ({ledger_check.get('reason')})"
                    )

                run_row = conn.execute("SELECT * FROM capsule_runs WHERE op_id = ?", (op_id,)).fetchone()
                if not run_row:
                    raise KeyError(f"Capsule run not found: {op_id}")
                if str(run_row["status"]) != CapsuleRunStatus.AWAITING_GATE.value:
                    raise LedgerGateError(
                        f"Gate for '{op_id}' is not awaiting decision (current status={run_row['status']})"
                    )

                if self._shares_ledger_db:
                    prior_evts = self._fetch_ledger_op_checkpoints_on_conn(conn, op_id)
                    if any(
                        lp.get("stage") in (
                            CapsuleStage.LEDGER_GATE_APPROVED.value,
                            CapsuleStage.LEDGER_GATE_REJECTED.value,
                            CapsuleStage.SEALED_OUTPUT.value,
                        )
                        for _, _, _, lp in prior_evts
                    ):
                        raise LedgerGateError(f"ImmutableLedger already contains a terminal/gate decision for '{op_id}'")

                expected_gate_id = str(run_row["gate_id"] or "")
                if gate_id and str(gate_id).strip() != expected_gate_id:
                    raise LedgerGateError(
                        f"Gate ID mismatch for '{op_id}' (expected {expected_gate_id}, got {gate_id})"
                    )

                open_row = conn.execute(
                    """
                    SELECT checkpoint_hash, ledger_event_hash, payload_json
                    FROM capsule_checkpoints
                    WHERE op_id = ? AND stage = ?
                    ORDER BY step_index DESC LIMIT 1
                    """,
                    (op_id, CapsuleStage.LEDGER_GATE_OPENED.value),
                ).fetchone()
                if not open_row:
                    raise LedgerGateError(f"Missing LEDGER_GATE_OPENED checkpoint for '{op_id}'")

                open_payload = json.loads(str(open_row["payload_json"]))
                plan_chk_hash = str(open_payload.get("plan_checkpoint_hash") or "")

                stage = (
                    CapsuleStage.LEDGER_GATE_APPROVED
                    if norm == "APPROVED"
                    else CapsuleStage.LEDGER_GATE_REJECTED
                )
                new_status = (
                    CapsuleRunStatus.GATE_APPROVED
                    if norm == "APPROVED"
                    else CapsuleRunStatus.GATE_REJECTED
                )

                gate_chk, merkle_root, chk_count = self._append_checkpoint_locked(
                    conn,
                    op_id=op_id,
                    stage=stage,
                    payload={
                        "actor": clean_actor,
                        "decision": norm,
                        "gate_id": expected_gate_id,
                        "gate_open_checkpoint_hash": str(open_row["checkpoint_hash"]),
                        "gate_open_ledger_hash": str(open_row["ledger_event_hash"]),
                        "plan_checkpoint_hash": plan_chk_hash,
                        "reason": clean_reason,
                    },
                    extra_ledger_fields={
                        "actor": clean_actor,
                        "decision": norm,
                        "gate_id": expected_gate_id,
                        "gate_open_ledger_hash": str(open_row["ledger_event_hash"]),
                        "plan_checkpoint_hash": plan_chk_hash,
                    },
                )

                now_iso = datetime.now(timezone.utc).isoformat()
                preview = f"[LEDGER GATE REJECTED by {clean_actor}] {clean_reason}".strip() if norm == "REJECTED" else ""
                conn.execute(
                    """
                    UPDATE capsule_runs
                    SET status = ?, merkle_root = ?, checkpoint_count = ?, updated_at = ?,
                        output_preview = CASE WHEN ? != '' THEN ? ELSE output_preview END
                    WHERE op_id = ?
                    """,
                    (new_status.value, merkle_root, chk_count, now_iso, preview, preview, op_id),
                )

            return {
                "op_id": op_id,
                "gate_id": expected_gate_id,
                "decision": norm,
                "status": new_status.value,
                "merkle_root": merkle_root,
                "checkpoint_count": chk_count,
                "gate_checkpoint": gate_chk,
            }

    def _verify_and_extract_resumable_locked(
        self,
        conn: sqlite3.Connection,
        op_id: str,
    ) -> Tuple[Dict[str, Any], OperationPlan, str]:
        """Verify full `ImmutableLedger` chain + 1-to-1 checkpoint completeness + gate proof BEFORE resuming."""
        ledger_ver = self.ledger.verify(_conn=conn if self._shares_ledger_db else None)
        if not ledger_ver.get("valid"):
            raise LedgerGateError(
                f"Cannot resume '{op_id}': ImmutableLedger tampered ({ledger_ver.get('reason')})"
            )

        run_row = conn.execute("SELECT * FROM capsule_runs WHERE op_id = ?", (op_id,)).fetchone()
        if not run_row:
            raise KeyError(f"Capsule run not found: {op_id}")

        cur_status = str(run_row["status"])
        chk_rows = conn.execute(
            "SELECT * FROM capsule_checkpoints WHERE op_id = ? ORDER BY step_index ASC",
            (op_id,),
        ).fetchall()
        if len(chk_rows) < 2:
            raise CapsuleStateError(f"Capsule '{op_id}' is missing SEALED_INPUT / SEALED_PLAN checkpoints")

        # 1. Verify every checkpoint hash AND cross-verify 1-to-1 completeness against `control_plane_ledger`!
        prev_chk = ""
        parsed_chks: List[Dict[str, Any]] = []
        for idx, r in enumerate(chk_rows):
            if int(r["step_index"]) != idx:
                raise LedgerGateError(f"Non-contiguous checkpoint index at step {idx} for '{op_id}'")
            if str(r["prev_checkpoint_hash"]) != prev_chk:
                raise LedgerGateError(f"Broken checkpoint chain at step {idx} for '{op_id}'")

            payload = json.loads(str(r["payload_json"]))
            expected_chk = compute_checkpoint_hash(
                op_id=op_id,
                step_index=idx,
                stage=str(r["stage"]),
                prev_checkpoint_hash=prev_chk,
                ledger_event_hash=str(r["ledger_event_hash"]),
                payload=payload,
            )
            if expected_chk != str(r["checkpoint_hash"]):
                raise LedgerGateError(f"Tampered checkpoint payload/hash at step {idx} for '{op_id}'")

            if self._shares_ledger_db:
                ledger_row = conn.execute(
                    "SELECT seq, payload_json, event_hash FROM control_plane_ledger WHERE event_id = ?",
                    (str(r["ledger_event_id"]),),
                ).fetchone()
                if not ledger_row or str(ledger_row["event_hash"]) != str(r["ledger_event_hash"]):
                    raise LedgerGateError(f"Checkpoint step {idx} is unanchored or mismatched in ImmutableLedger")

                ledger_payload = json.loads(str(ledger_row["payload_json"]))
                if ledger_payload.get("checkpoint_payload_sha256") != sha256_hex(canonical_json(payload)):
                    raise LedgerGateError(f"Checkpoint step {idx} payload digest does not match ImmutableLedger anchor")
                ledger_seq_val = int(ledger_row["seq"])
            else:
                ledger_seq_val = int(r["ledger_seq"])

            prev_chk = expected_chk
            parsed_chks.append(
                {
                    "step_index": idx,
                    "stage": str(r["stage"]),
                    "checkpoint_hash": expected_chk,
                    "ledger_seq": ledger_seq_val,
                    "ledger_event_id": str(r["ledger_event_id"]),
                    "ledger_event_hash": str(r["ledger_event_hash"]),
                    "payload": payload,
                }
            )

        # Unconditional ledger-truncation & replay guard across ALL runs (gated and non-gated)!
        ledger_op_evts: List[Tuple[int, str, str, Dict[str, Any]]] = []
        if self._shares_ledger_db:
            ledger_op_evts = self._fetch_ledger_op_checkpoints_on_conn(conn, op_id)
            for _, _, _, lp in ledger_op_evts:
                if lp.get("stage") == CapsuleStage.LEDGER_GATE_REJECTED.value:
                    raise LedgerGateError(f"Ledger gate for '{op_id}' was REJECTED in ImmutableLedger")
                if lp.get("stage") == CapsuleStage.SEALED_OUTPUT.value:
                    raise CapsuleStateError(f"Capsule '{op_id}' already sealed output in ImmutableLedger")
            if len(ledger_op_evts) != len(parsed_chks):
                raise LedgerGateError(
                    f"Checkpoint truncation detected: ImmutableLedger has {len(ledger_op_evts)} "
                    f"checkpoint(s) for '{op_id}', but capsule_checkpoints has {len(parsed_chks)}"
                )
            for idx, (l_seq, l_eid, l_ehash, _) in enumerate(ledger_op_evts):
                if (
                    parsed_chks[idx]["ledger_event_id"] != l_eid
                    or parsed_chks[idx]["ledger_event_hash"] != l_ehash
                    or parsed_chks[idx]["ledger_seq"] != l_seq
                ):
                    raise LedgerGateError(
                        f"Checkpoint anchor order mismatch against ImmutableLedger at step {idx} for '{op_id}'"
                    )

        sealed_input = parsed_chks[0]["payload"]
        sealed_plan_dict = parsed_chks[1]["payload"]
        plan_chk_hash = parsed_chks[1]["checkpoint_hash"]

        if any(c["stage"] == CapsuleStage.SEALED_OUTPUT.value for c in parsed_chks):
            raise CapsuleStateError(f"Capsule '{op_id}' has already sealed its output and cannot be re-executed")

        # 2. Drain guard
        drain_info = self._read_drain_mode_on_conn(conn)
        if drain_info["draining"]:
            raise CapsuleStateError(
                "Control Plane is currently in DRAINING mode; lift drain mode before resuming checkpoints"
            )

        # 3. Enforce HITL Gate strictly THROUGH `control_plane_ledger`, NOT via `capsule_runs.status`!
        needs_gate = bool(
            sealed_input.get("require_gate")
            or sealed_plan_dict.get("require_gate")
            or int(run_row["require_gate"] or 0)
            or any(c["stage"] == CapsuleStage.LEDGER_GATE_OPENED.value for c in parsed_chks)
            or any(lp.get("stage") == CapsuleStage.LEDGER_GATE_OPENED.value for _, _, _, lp in ledger_op_evts)
        )
        if needs_gate:
            gate_open_evt: Optional[Tuple[int, str, Dict[str, Any]]] = None
            gate_approved_evt: Optional[Tuple[int, str, Dict[str, Any]]] = None
            for l_seq, _, l_ehash, lp in ledger_op_evts:
                stg = lp.get("stage")
                if stg == CapsuleStage.LEDGER_GATE_OPENED.value:
                    gate_open_evt = (l_seq, l_ehash, lp)
                elif stg == CapsuleStage.LEDGER_GATE_REJECTED.value:
                    raise LedgerGateError(f"Ledger gate for '{op_id}' was REJECTED in ImmutableLedger")
                elif stg == CapsuleStage.LEDGER_GATE_APPROVED.value:
                    gate_approved_evt = (l_seq, l_ehash, lp)
                elif stg == CapsuleStage.SEALED_OUTPUT.value:
                    raise CapsuleStateError(f"Ledger gate for '{op_id}' was already consumed")

            if gate_open_evt is None:
                raise LedgerGateError(f"Missing LEDGER_GATE_OPENED event in ImmutableLedger for '{op_id}'")
            if gate_approved_evt is None:
                raise LedgerGateError(
                    f"Execution blocked: '{op_id}' requires LEDGER_GATE_APPROVED in ImmutableLedger"
                )
            open_seq, open_hash, open_lp = gate_open_evt
            app_seq, _, app_lp = gate_approved_evt
            if app_seq <= open_seq:
                raise LedgerGateError(f"Invalid ledger gate ordering for '{op_id}'")
            if (
                app_lp.get("decision") != "APPROVED"
                or app_lp.get("gate_id") != open_lp.get("gate_id")
                or app_lp.get("gate_open_ledger_hash") != open_hash
                or app_lp.get("plan_checkpoint_hash") != plan_chk_hash
            ):
                raise LedgerGateError(f"Cryptographic gate binding mismatch in ImmutableLedger for '{op_id}'")
        else:
            if cur_status not in (CapsuleRunStatus.PAUSED_DRAIN.value,):
                raise CapsuleStateError(f"Capsule '{op_id}' is not in a resumable state (status={cur_status})")

        if cur_status == CapsuleRunStatus.RUNNING.value:
            raise CapsuleStateError(f"Capsule '{op_id}' is already RUNNING")

        plan_obj = OperationPlan(
            op_id=op_id,
            objective=str(sealed_plan_dict["objective"]),
            intent=str(sealed_plan_dict["intent"]),
            intent_confidence=float(sealed_plan_dict["intent_confidence"]),
            primary_target=str(sealed_plan_dict["primary_target"]),
            primary_tier=str(sealed_plan_dict["primary_tier"]),
            fallback_chain=[str(x) for x in (sealed_plan_dict.get("fallback_chain") or [])],
            preflight_actions=[str(x) for x in (sealed_plan_dict.get("preflight_actions") or [])],
            hardware_guard=str(sealed_plan_dict.get("hardware_guard") or "nominal"),
            local_vram_free_mb=int(sealed_plan_dict.get("local_vram_free_mb") or 0),
            local_vram_total_mb=int(sealed_plan_dict.get("local_vram_total_mb") or 0),
            resources_online=int(sealed_plan_dict.get("resources_online") or 0),
            rationale=str(sealed_plan_dict.get("rationale") or ""),
        )
        return sealed_input, plan_obj, str(run_row["session_id"] or "")

    def resume_run(
        self,
        op_id: str,
        executor_fn: Callable[[str, OperationPlan, Dict[str, Any]], Dict[str, Any]],
    ) -> Dict[str, Any]:
        """Deterministically resume a gated or drain-paused run from its sealed checkpoint."""
        if not is_valid_op_id(op_id):
            raise ValueError(f"Invalid op_id: {op_id!r}")

        with self._lock:
            with self._write_tx() as conn:
                sealed_input, plan, saved_session_id = self._verify_and_extract_resumable_locked(conn, op_id)
                _, merkle_root, chk_count = self._append_checkpoint_locked(
                    conn,
                    op_id=op_id,
                    stage=CapsuleStage.CHECKPOINT_RESUMED,
                    payload={
                        "primary_target": plan.primary_target,
                        "resumed_from_intent": plan.intent,
                    },
                )
                now_iso = datetime.now(timezone.utc).isoformat()
                conn.execute(
                    "UPDATE capsule_runs SET status = ?, merkle_root = ?, checkpoint_count = ?, updated_at = ? WHERE op_id = ?",
                    (CapsuleRunStatus.RUNNING.value, merkle_root, chk_count, now_iso, op_id),
                )

        t0 = time.perf_counter()
        try:
            exec_res = executor_fn(str(sealed_input["objective"]), plan, sealed_input)
        except Exception as exc:
            fail_ms = round((time.perf_counter() - t0) * 1000.0, 2)
            sealed = self.seal_output(
                op_id,
                executed_target=plan.primary_target,
                model_used=plan.primary_target,
                status="FAILED",
                content=f"[Error: {exc}]",
                reasoning_trace=str(exc),
                latency_ms=fail_ms,
                session_id=saved_session_id,
                error=str(exc),
            )
            raise CapsuleError(f"Execution failed after checkpoint resume ({sealed['merkle_root'][:12]}): {exc}") from exc

        elapsed_ms = float(exec_res.get("latency_ms") or round((time.perf_counter() - t0) * 1000.0, 2))
        content = str(exec_res.get("content") or "")
        executed_target = str(exec_res.get("executed_target") or plan.primary_target)
        model_used = str(exec_res.get("model_used") or executed_target)
        reasoning_trace = str(exec_res.get("reasoning_trace") or plan.rationale)
        final_sid = str(exec_res.get("session_id") or saved_session_id or "")
        run_status = str(exec_res.get("status") or "COMPLETE").upper()
        if run_status not in ("COMPLETE", "FAILED"):
            run_status = "COMPLETE"

        sealed = self.seal_output(
            op_id,
            executed_target=executed_target,
            model_used=model_used,
            status=run_status,
            content=content,
            reasoning_trace=reasoning_trace,
            latency_ms=elapsed_ms,
            session_id=final_sid,
            degraded=bool(exec_res.get("degraded", False)),
            error=str(exec_res.get("error") or ""),
        )
        return {
            "op_id": op_id,
            "status": run_status,
            "plan": plan.to_dict(),
            "executed_target": executed_target,
            "model_used": model_used,
            "content": content,
            "reasoning_trace": reasoning_trace,
            "latency_ms": elapsed_ms,
            "session_id": final_sid,
            "merkle_root": sealed["merkle_root"],
            "checkpoint_count": sealed["checkpoint_count"],
        }

    def seal_output(
        self,
        op_id: str,
        *,
        executed_target: str,
        model_used: str,
        status: str = "COMPLETE",
        content: str = "",
        reasoning_trace: str = "",
        latency_ms: float = 0.0,
        session_id: str = "",
        degraded: bool = False,
        error: str = "",
    ) -> Dict[str, Any]:
        """Append the terminal SEALED_OUTPUT checkpoint and finalize the run's Merkle root."""
        if not is_valid_op_id(op_id):
            raise ValueError(f"Invalid op_id: {op_id!r}")
        norm_status = "FAILED" if str(status).upper() in ("FAILED", "ERROR", "ABORTED") else "COMPLETE"
        safe_lat = round(float(latency_ms), 2) if isinstance(latency_ms, (int, float)) and math.isfinite(float(latency_ms)) else 0.0
        clean_content = _sanitize_utf8_text(content)
        clean_reason = _sanitize_utf8_text(reasoning_trace)
        preview = _redact_text(clean_content, max_len=4000)

        out_payload: Dict[str, Any] = {
            "degraded": bool(degraded),
            "error": _redact_text(str(error), max_len=500) if error else "",
            "executed": norm_status == "COMPLETE",
            "executed_target": _sanitize_utf8_text(executed_target)[:120],
            "latency_ms": safe_lat,
            "model_used": _sanitize_utf8_text(model_used)[:120],
            "output_char_len": len(clean_content),
            "output_preview": preview,
            "output_sha256": sha256_hex(preview),
            "reasoning_sha256": sha256_hex(clean_reason[:4000]),
            "session_id": _sanitize_utf8_text(session_id)[:64],
            "status": norm_status,
        }

        with self._lock:
            with self._write_tx() as conn:
                run_row = conn.execute("SELECT status FROM capsule_runs WHERE op_id = ?", (op_id,)).fetchone()
                if not run_row:
                    raise KeyError(f"Capsule run not found: {op_id}")
                cur_status = str(run_row["status"])
                already_out = conn.execute(
                    "SELECT 1 FROM capsule_checkpoints WHERE op_id = ? AND stage = ?",
                    (op_id, CapsuleStage.SEALED_OUTPUT.value),
                ).fetchone()
                if already_out:
                    raise CapsuleStateError(f"SEALED_OUTPUT already recorded for '{op_id}'")
                if self._shares_ledger_db:
                    prior_evts = self._fetch_ledger_op_checkpoints_on_conn(conn, op_id)
                    if any(lp.get("stage") == CapsuleStage.SEALED_OUTPUT.value for _, _, _, lp in prior_evts):
                        raise CapsuleStateError(f"SEALED_OUTPUT already anchored in ImmutableLedger for '{op_id}'")
                    if any(lp.get("stage") == CapsuleStage.LEDGER_GATE_REJECTED.value for _, _, _, lp in prior_evts):
                        raise LedgerGateError(f"Cannot seal output: Ledger gate for '{op_id}' was REJECTED")
                if cur_status in (
                    CapsuleRunStatus.AWAITING_GATE.value,
                    CapsuleRunStatus.GATE_APPROVED.value,
                    CapsuleRunStatus.GATE_REJECTED.value,
                ):
                    raise LedgerGateError(
                        f"Cannot seal output directly on gated run '{op_id}' while status={cur_status} (must resume_run)"
                    )
                if cur_status != CapsuleRunStatus.RUNNING.value:
                    raise CapsuleStateError(
                        f"Cannot seal output for '{op_id}' when status={cur_status} (expected RUNNING)"
                    )

                chk_out, merkle_root, chk_count = self._append_checkpoint_locked(
                    conn,
                    op_id=op_id,
                    stage=CapsuleStage.SEALED_OUTPUT,
                    payload=out_payload,
                )
                now_iso = datetime.now(timezone.utc).isoformat()
                conn.execute(
                    """
                    UPDATE capsule_runs
                    SET status = ?, executed_target = ?, merkle_root = ?, checkpoint_count = ?,
                        latency_ms = ?, output_preview = ?,
                        session_id = CASE WHEN ? != '' THEN ? ELSE session_id END,
                        updated_at = ?
                    WHERE op_id = ?
                    """,
                    (
                        norm_status,
                        out_payload["executed_target"],
                        merkle_root,
                        chk_count,
                        safe_lat,
                        preview[:1000],
                        out_payload["session_id"],
                        out_payload["session_id"],
                        now_iso,
                        op_id,
                    ),
                )
            return {
                "op_id": op_id,
                "status": norm_status,
                "merkle_root": merkle_root,
                "checkpoint_count": chk_count,
                "output_checkpoint": chk_out,
            }

    # ── Queries & Portable Proof Export ─────────────────────────────────

    def get_run(self, op_id: str) -> Optional[Dict[str, Any]]:
        if not is_valid_op_id(op_id):
            return None
        with self._lock:
            with self._connect() as conn:
                run_row = conn.execute("SELECT * FROM capsule_runs WHERE op_id = ?", (op_id,)).fetchone()
                if not run_row:
                    return None
                chk_rows = conn.execute(
                    "SELECT * FROM capsule_checkpoints WHERE op_id = ? ORDER BY step_index ASC",
                    (op_id,),
                ).fetchall()
        checkpoints: List[Dict[str, Any]] = []
        for r in chk_rows:
            checkpoints.append(
                {
                    "step_index": int(r["step_index"]),
                    "checkpoint_id": str(r["checkpoint_id"]),
                    "stage": str(r["stage"]),
                    "created_at": str(r["created_at"]),
                    "prev_checkpoint_hash": str(r["prev_checkpoint_hash"]),
                    "checkpoint_hash": str(r["checkpoint_hash"]),
                    "ledger_seq": int(r["ledger_seq"]),
                    "ledger_event_id": str(r["ledger_event_id"]),
                    "ledger_event_hash": str(r["ledger_event_hash"]),
                    "payload": json.loads(str(r["payload_json"])),
                }
            )
        run_dict = dict(run_row)
        run_dict["prefer_local"] = bool(run_dict.get("prefer_local"))
        run_dict["require_gate"] = bool(run_dict.get("require_gate"))
        run_dict["checkpoints"] = checkpoints
        return run_dict

    def list_runs(
        self,
        *,
        status: Optional[str] = None,
        limit: int = 30,
        oldest_first: bool = False,
    ) -> List[Dict[str, Any]]:
        lim = max(1, min(200, int(limit or 30)))
        order_sql = "created_at ASC, rowid ASC" if oldest_first else "updated_at DESC, rowid DESC"
        with self._lock:
            with self._connect() as conn:
                if status:
                    rows = conn.execute(
                        f"SELECT * FROM capsule_runs WHERE status = ? ORDER BY {order_sql} LIMIT ?",
                        (str(status), lim),
                    ).fetchall()
                else:
                    rows = conn.execute(
                        f"SELECT * FROM capsule_runs ORDER BY {order_sql} LIMIT ?",
                        (lim,),
                    ).fetchall()
        out: List[Dict[str, Any]] = []
        for r in rows:
            d = dict(r)
            d["prefer_local"] = bool(d.get("prefer_local"))
            d["require_gate"] = bool(d.get("require_gate"))
            out.append(d)
        return out

    def summary(self) -> Dict[str, Any]:
        with self._lock:
            with self._connect() as conn:
                counts_rows = conn.execute(
                    "SELECT status, COUNT(*) as cnt FROM capsule_runs GROUP BY status"
                ).fetchall()
                drain = self._read_drain_mode_on_conn(conn)
                ledger_status = self.ledger.verify(_conn=conn if self._shares_ledger_db else None)
            counts = {str(r["status"]): int(r["cnt"]) for r in counts_rows}
            total = sum(counts.values())
        return {
            "total_capsules": total,
            "awaiting_gate_count": counts.get(CapsuleRunStatus.AWAITING_GATE.value, 0),
            "gate_approved_count": counts.get(CapsuleRunStatus.GATE_APPROVED.value, 0),
            "paused_drain_count": counts.get(CapsuleRunStatus.PAUSED_DRAIN.value, 0),
            "completed_count": counts.get(CapsuleRunStatus.COMPLETE.value, 0),
            "rejected_count": counts.get(CapsuleRunStatus.GATE_REJECTED.value, 0),
            "failed_count": counts.get(CapsuleRunStatus.FAILED.value, 0),
            "drain": drain,
            "ledger": ledger_status,
        }

    def export_capsule(self, op_id: str) -> Optional[Dict[str, Any]]:
        """Export a self-contained, zero-trust `.jproof.json` Proof Capsule for `op_id`."""
        if not is_valid_op_id(op_id):
            return None
        with self._lock:
            with self._connect() as conn:
                run_row = conn.execute("SELECT * FROM capsule_runs WHERE op_id = ?", (op_id,)).fetchone()
                if not run_row:
                    return None
                chk_rows = conn.execute(
                    "SELECT * FROM capsule_checkpoints WHERE op_id = ? ORDER BY step_index ASC",
                    (op_id,),
                ).fetchall()
                if self._shares_ledger_db:
                    ledger_op_evts = self._fetch_ledger_op_checkpoints_on_conn(conn, op_id)
                    if len(ledger_op_evts) != len(chk_rows):
                        raise LedgerGateError(
                            f"Refusing export: checkpoint table ({len(chk_rows)}) diverges from "
                            f"ImmutableLedger ({len(ledger_op_evts)}) for '{op_id}'"
                        )
                w_sha = str(run_row["frank_weights_sha256"])
                w_row = conn.execute(
                    "SELECT * FROM capsule_weight_blobs WHERE weights_sha256 = ?",
                    (w_sha,),
                ).fetchone()

        if not w_row:
            raise CapsuleError(f"Archived Frank-v1 weights blob missing for {w_sha}")

        all_chk_hashes = [str(r["checkpoint_hash"]) for r in chk_rows]
        merkle_root = compute_merkle_root(all_chk_hashes)

        exported_chks: List[Dict[str, Any]] = []
        for idx, r in enumerate(chk_rows):
            exported_chks.append(
                {
                    "step_index": int(r["step_index"]),
                    "checkpoint_id": str(r["checkpoint_id"]),
                    "stage": str(r["stage"]),
                    "created_at": str(r["created_at"]),
                    "prev_checkpoint_hash": str(r["prev_checkpoint_hash"]),
                    "checkpoint_hash": str(r["checkpoint_hash"]),
                    "merkle_proof": compute_merkle_inclusion_proof(all_chk_hashes, idx),
                    "ledger_anchor": {
                        "seq": int(r["ledger_seq"]),
                        "event_id": str(r["ledger_event_id"]),
                        "previous_hash": str(r["ledger_prev_hash"]),
                        "payload": json.loads(str(r["ledger_payload_json"])),
                        "event_hash": str(r["ledger_event_hash"]),
                    },
                    "payload": json.loads(str(r["payload_json"])),
                }
            )

        capsule_body: Dict[str, Any] = {
            "schema": CAPSULE_SCHEMA,
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "op_id": str(run_row["op_id"]),
            "status": str(run_row["status"]),
            "mode": str(run_row["mode"]),
            "require_gate": bool(run_row["require_gate"]),
            "gate_id": str(run_row["gate_id"] or ""),
            "merkle_root": merkle_root,
            "checkpoint_count": len(exported_chks),
            "frank_router_proof": {
                "model_name": str(w_row["model_name"]),
                "version": str(w_row["version"]),
                "param_count": int(w_row["param_count"]),
                "encoding": "frnk64v1+zlib+base64",
                "weights_sha256": str(w_row["weights_sha256"]),
                "weights_blob_b64": str(w_row["blob_b64"]),
            },
            "checkpoints": exported_chks,
        }
        capsule_body["capsule_digest_sha256"] = sha256_hex(canonical_json(capsule_body))
        return capsule_body


# =====================================================================
# 5. STATELESS ZERO-TRUST VERIFIER (NO DB / NO NETWORK / NO SERVER TRUST)
# =====================================================================


def verify_proof_capsule(capsule: Any) -> Dict[str, Any]:
    """Independently verify a `.jproof.json` Proof Capsule from pure mathematics & neural replay.

    Requires ZERO access to Jupiter Studio's database, environment, or server state.
    """
    t0 = time.perf_counter()
    errors: List[str] = []
    checks: Dict[str, Dict[str, Any]] = {
        "schema_and_structure": {"passed": False, "detail": "Not evaluated"},
        "checkpoint_hash_chain": {"passed": False, "detail": "Not evaluated"},
        "ledger_anchor_proofs": {"passed": False, "detail": "Not evaluated"},
        "merkle_root_proof": {"passed": False, "detail": "Not evaluated"},
        "deterministic_neural_router_replay": {"passed": False, "detail": "Not evaluated"},
        "ledger_gate_enforcement_proof": {"passed": False, "detail": "Not evaluated"},
    }
    replay_info: Dict[str, Any] = {}

    if not isinstance(capsule, dict):
        errors.append("Capsule root must be a JSON object")
        checks["schema_and_structure"]["detail"] = errors[-1]
        return {
            "valid": False,
            "schema": None,
            "op_id": None,
            "verification_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            "checks": checks,
            "replay": replay_info,
            "errors": errors,
        }

    schema = capsule.get("schema")
    op_id = capsule.get("op_id")
    checkpoints = capsule.get("checkpoints")
    merkle_expected = capsule.get("merkle_root")

    # ── Check 1: Schema, Capsule Envelope Digest & Contiguous Structure ──
    struct_errs: List[str] = []
    if schema != CAPSULE_SCHEMA:
        struct_errs.append(f"Unsupported capsule schema: {schema!r} (expected {CAPSULE_SCHEMA!r})")
    if not is_valid_op_id(op_id):
        struct_errs.append(f"Invalid op_id: {op_id!r}")
    if not isinstance(checkpoints, list) or not (2 <= len(checkpoints) <= MAX_CHECKPOINTS_PER_RUN):
        struct_errs.append("Capsule must contain between 2 and 64 checkpoints")
    if not isinstance(merkle_expected, str) or not _HEX64_RE.match(merkle_expected):
        struct_errs.append("Invalid or missing 64-hex merkle_root")

    claimed_digest = capsule.get("capsule_digest_sha256")
    if isinstance(claimed_digest, str) and _HEX64_RE.match(claimed_digest):
        try:
            body_copy = {k: v for k, v in capsule.items() if k != "capsule_digest_sha256"}
            recomputed_digest = sha256_hex(canonical_json(body_copy))
            if recomputed_digest != claimed_digest:
                struct_errs.append("Outer capsule_digest_sha256 mismatch (envelope modified after export)")
        except Exception as exc:
            struct_errs.append(f"Canonical serialization failed: {exc}")
    else:
        struct_errs.append("Missing or invalid 64-hex capsule_digest_sha256")

    valid_stages = {s.value for s in CapsuleStage}
    if isinstance(checkpoints, list) and checkpoints:
        for idx, chk in enumerate(checkpoints):
            if not isinstance(chk, dict):
                struct_errs.append(f"Checkpoint[{idx}] is not an object")
                break
            step_idx = chk.get("step_index")
            if isinstance(step_idx, bool) or step_idx != idx:
                struct_errs.append(f"Checkpoint[{idx}] has non-contiguous step_index={step_idx!r}")
            stg = chk.get("stage")
            if stg not in valid_stages:
                struct_errs.append(f"Checkpoint[{idx}] has unknown stage {stg!r}")
            if not isinstance(chk.get("payload"), dict):
                struct_errs.append(f"Checkpoint[{idx}] payload must be an object")
        if len(checkpoints) >= 2 and isinstance(checkpoints[0], dict) and isinstance(checkpoints[1], dict):
            if checkpoints[0].get("stage") != CapsuleStage.SEALED_INPUT.value:
                struct_errs.append("Checkpoint[0] must be SEALED_INPUT")
            if checkpoints[1].get("stage") != CapsuleStage.SEALED_PLAN.value:
                struct_errs.append("Checkpoint[1] must be SEALED_PLAN")

    if capsule.get("checkpoint_count") != (len(checkpoints) if isinstance(checkpoints, list) else -1):
        struct_errs.append("checkpoint_count does not match len(checkpoints)")

    if struct_errs:
        errors.extend(struct_errs)
        checks["schema_and_structure"] = {"passed": False, "detail": "; ".join(struct_errs)}
    else:
        checks["schema_and_structure"] = {
            "passed": True,
            "detail": f"Valid {CAPSULE_SCHEMA} envelope ({len(checkpoints)} contiguous checkpoints)",
        }

    if not isinstance(checkpoints, list) or len(checkpoints) < 2 or not all(isinstance(c, dict) for c in checkpoints):
        return {
            "valid": False,
            "schema": schema,
            "op_id": op_id,
            "verification_ms": round((time.perf_counter() - t0) * 1000.0, 3),
            "checks": checks,
            "replay": replay_info,
            "errors": errors,
        }

    # ── Check 2: Per-Run Checkpoint SHA-256 Chain ─────────────────────────
    chain_errs: List[str] = []
    prev_chk_hash = ""
    computed_chk_hashes: List[str] = []
    for idx, chk in enumerate(checkpoints):
        rec_prev = chk.get("prev_checkpoint_hash")
        rec_hash = chk.get("checkpoint_hash")
        anchor = chk.get("ledger_anchor") if isinstance(chk.get("ledger_anchor"), dict) else {}
        ledger_evt_hash = str(anchor.get("event_hash") or "")
        payload = chk.get("payload") if isinstance(chk.get("payload"), dict) else {}

        if rec_prev != prev_chk_hash:
            chain_errs.append(f"Step {idx}: prev_checkpoint_hash mismatch")
        try:
            expected_chk = compute_checkpoint_hash(
                op_id=str(op_id),
                step_index=idx,
                stage=str(chk.get("stage") or ""),
                prev_checkpoint_hash=str(rec_prev or ""),
                ledger_event_hash=ledger_evt_hash,
                payload=payload,
            )
        except Exception as exc:
            chain_errs.append(f"Step {idx}: canonical hash error ({exc})")
            expected_chk = ""

        if not isinstance(rec_hash, str) or not _HEX64_RE.match(rec_hash) or rec_hash != expected_chk:
            chain_errs.append(f"Step {idx} ({chk.get('stage')}): checkpoint_hash mismatch (tampering detected)")

        computed_chk_hashes.append(rec_hash if isinstance(rec_hash, str) and _HEX64_RE.match(rec_hash) else sha256_hex(f"invalid-{idx}"))
        prev_chk_hash = str(rec_hash or "")

    if chain_errs:
        errors.extend(chain_errs)
        checks["checkpoint_hash_chain"] = {"passed": False, "detail": "; ".join(chain_errs)}
    else:
        checks["checkpoint_hash_chain"] = {
            "passed": True,
            "detail": f"All {len(checkpoints)} checkpoint SHA-256 links verified",
        }

    # ── Check 3: ImmutableLedger Anchor Preimage & Monotonicity Proofs ────
    ledger_errs: List[str] = []
    last_seq = 0
    last_evt_hash = ""
    for idx, chk in enumerate(checkpoints):
        anchor = chk.get("ledger_anchor")
        if not isinstance(anchor, dict):
            ledger_errs.append(f"Step {idx}: missing ledger_anchor object")
            continue
        seq = anchor.get("seq")
        prev_h = anchor.get("previous_hash")
        lp = anchor.get("payload")
        evt_h = anchor.get("event_hash")

        if isinstance(seq, bool) or not isinstance(seq, int) or seq <= last_seq:
            ledger_errs.append(f"Step {idx}: non-monotonic ledger_anchor.seq={seq!r}")
        if not isinstance(prev_h, str) or (prev_h != "" and not _HEX64_RE.match(prev_h)):
            ledger_errs.append(f"Step {idx}: invalid ledger_anchor.previous_hash")
        if seq == 1 and prev_h != "":
            ledger_errs.append("Step 0: genesis seq=1 must have empty previous_hash")
        if idx > 0 and isinstance(seq, int) and seq == last_seq + 1 and prev_h != last_evt_hash:
            ledger_errs.append(f"Step {idx}: adjacent ledger seq {seq} previous_hash != step {idx - 1} event_hash")

        if not isinstance(lp, dict):
            ledger_errs.append(f"Step {idx}: ledger_anchor.payload must be an object")
            continue
        try:
            lp_canon = canonical_json(lp)
            recomputed_evt_h = sha256_hex(f"{prev_h}{lp_canon}")
            if evt_h != recomputed_evt_h:
                ledger_errs.append(f"Step {idx}: ledger_anchor.event_hash SHA-256 preimage mismatch")
            chk_payload_canon = canonical_json(chk.get("payload") or {})
            if lp.get("checkpoint_payload_sha256") != sha256_hex(chk_payload_canon):
                ledger_errs.append(f"Step {idx}: ledger_anchor payload digest != checkpoint payload SHA-256")
            if (
                lp.get("op_id") != op_id
                or lp.get("step_index") != idx
                or lp.get("stage") != chk.get("stage")
                or lp.get("prev_checkpoint_hash") != chk.get("prev_checkpoint_hash")
            ):
                ledger_errs.append(f"Step {idx}: ledger_anchor metadata does not match checkpoint")
        except Exception as exc:
            ledger_errs.append(f"Step {idx}: ledger anchor verification error ({exc})")

        if isinstance(seq, int) and not isinstance(seq, bool):
            last_seq = seq
        last_evt_hash = str(evt_h or "")

    if ledger_errs:
        errors.extend(ledger_errs)
        checks["ledger_anchor_proofs"] = {"passed": False, "detail": "; ".join(ledger_errs)}
    else:
        checks["ledger_anchor_proofs"] = {
            "passed": True,
            "detail": f"All {len(checkpoints)} ImmutableLedger SHA-256 anchors & payload bindings verified",
        }

    # ── Check 4: RFC-6962 Binary Merkle Root & Per-Leaf Inclusion Proofs ──
    merkle_errs: List[str] = []
    merkle_computed = ""
    try:
        raw_leaf_hashes = [str(c.get("checkpoint_hash") or "") for c in checkpoints]
        merkle_computed = compute_merkle_root(raw_leaf_hashes)
        if merkle_computed != merkle_expected:
            merkle_errs.append(f"Merkle root mismatch (expected {merkle_expected}, computed {merkle_computed})")
        for idx, c in enumerate(checkpoints):
            proof = c.get("merkle_proof")
            if not isinstance(proof, list) or not verify_merkle_inclusion_proof(
                raw_leaf_hashes[idx],
                proof,
                merkle_computed,
                leaf_index=idx,
                total_leaves=len(raw_leaf_hashes),
            ):
                merkle_errs.append(f"Step {idx}: invalid RFC-6962 Merkle inclusion proof")
    except Exception as exc:
        merkle_errs.append(f"Merkle tree computation failed: {exc}")

    if merkle_errs:
        errors.extend(merkle_errs)
        checks["merkle_root_proof"] = {"passed": False, "detail": "; ".join(merkle_errs)}
    else:
        checks["merkle_root_proof"] = {
            "passed": True,
            "detail": f"RFC-6962 Merkle root {merkle_computed[:16]}... & {len(checkpoints)} inclusion proofs verified",
        }

    # ── Check 5: Deterministic Frank-v1 Neural Forward Pass + Planner Replay
    replay_errs: List[str] = []
    sealed_input = checkpoints[0].get("payload") or {}
    sealed_plan = checkpoints[1].get("payload") or {}
    router_proof = capsule.get("frank_router_proof")

    if not isinstance(router_proof, dict):
        replay_errs.append("Missing frank_router_proof object")
    else:
        w_sha_input = sealed_input.get("frank_weights_sha256")
        w_sha_proof = router_proof.get("weights_sha256")
        if not isinstance(w_sha_input, str) or not _HEX64_RE.match(w_sha_input) or w_sha_input != w_sha_proof:
            replay_errs.append("frank_weights_sha256 mismatch between SEALED_INPUT and frank_router_proof")
        else:
            try:
                replayed_frank, verified_sha, param_count = unpack_frank_weights(
                    str(router_proof.get("weights_blob_b64") or ""),
                    expected_sha256=w_sha_input,
                )
                objective = str(sealed_input.get("objective") or "")
                if sha256_hex(objective) != sealed_input.get("objective_sha256"):
                    replay_errs.append("SEALED_INPUT objective_sha256 mismatch")

                replayed_pred = replayed_frank.predict(objective)
                rec_pred = sealed_input.get("frank_prediction") if isinstance(sealed_input.get("frank_prediction"), dict) else {}
                rec_probs = rec_pred.get("probs") if isinstance(rec_pred.get("probs"), dict) else {}
                rep_probs = replayed_pred.get("probs") or {}

                max_prob_delta = 0.0
                for k in set(rec_probs.keys()) | set(rep_probs.keys()):
                    max_prob_delta = max(max_prob_delta, abs(float(rec_probs.get(k, -1.0)) - float(rep_probs.get(k, 1.0))))
                max_prob_delta = round(max_prob_delta, 6)

                if replayed_pred["intent"] != rec_pred.get("intent"):
                    replay_errs.append(
                        f"Frank-v1 neural replay intent mismatch (recorded={rec_pred.get('intent')!r}, replayed={replayed_pred['intent']!r})"
                    )
                if abs(float(replayed_pred["confidence"]) - float(rec_pred.get("confidence", -1.0))) > 1e-6 or max_prob_delta > 1e-6:
                    replay_errs.append(f"Frank-v1 softmax probability drift exceeds tolerance (max_delta={max_prob_delta})")

                mode = str(sealed_input.get("mode") or capsule.get("mode") or "auto_plan")
                if mode == "auto_plan":
                    replayed_plan = OperationsPlanner.plan_objective(
                        objective,
                        gpu_profile=sanitize_gpu_snapshot(sealed_input.get("gpu_snapshot")),
                        models_info=sanitize_providers_snapshot(sealed_input.get("providers_snapshot")),
                        frank_prediction=replayed_pred,
                        prefer_local=bool(sealed_input.get("prefer_local", False)),
                        vault_facts=sanitize_vault_facts_snapshot(sealed_input.get("vault_facts_snapshot")),
                    )
                    if replayed_plan.intent != sealed_plan.get("intent"):
                        replay_errs.append(
                            f"Planner intent mismatch (recorded={sealed_plan.get('intent')!r}, replayed={replayed_plan.intent!r})"
                        )
                    if replayed_plan.primary_target != sealed_plan.get("primary_target"):
                        replay_errs.append(
                            f"Planner primary_target mismatch (recorded={sealed_plan.get('primary_target')!r}, replayed={replayed_plan.primary_target!r})"
                        )
                    if replayed_plan.primary_tier != sealed_plan.get("primary_tier"):
                        replay_errs.append(
                            f"Planner primary_tier mismatch (recorded={sealed_plan.get('primary_tier')!r}, replayed={replayed_plan.primary_tier!r})"
                        )
                    if replayed_plan.fallback_chain != sealed_plan.get("fallback_chain"):
                        replay_errs.append("Planner fallback_chain mismatch on deterministic replay")
                    if replayed_plan.hardware_guard != sealed_plan.get("hardware_guard"):
                        replay_errs.append(
                            f"Planner hardware_guard mismatch (recorded={sealed_plan.get('hardware_guard')!r}, replayed={replayed_plan.hardware_guard!r})"
                        )
                    if replayed_plan.preflight_actions != sealed_plan.get("preflight_actions"):
                        replay_errs.append("Planner preflight_actions mismatch on deterministic replay")

                    replay_info = {
                        "mode": mode,
                        "weights_sha256_verified": True,
                        "weights_sha256": verified_sha,
                        "param_count": param_count,
                        "recorded_frank_intent": rec_pred.get("intent"),
                        "replayed_frank_intent": replayed_pred["intent"],
                        "recorded_confidence": rec_pred.get("confidence"),
                        "replayed_confidence": replayed_pred["confidence"],
                        "max_prob_delta": max_prob_delta,
                        "recorded_primary_target": sealed_plan.get("primary_target"),
                        "replayed_primary_target": replayed_plan.primary_target,
                        "recorded_hardware_guard": sealed_plan.get("hardware_guard"),
                        "replayed_hardware_guard": replayed_plan.hardware_guard,
                        "recorded_fallback_chain": sealed_plan.get("fallback_chain"),
                        "replayed_fallback_chain": replayed_plan.fallback_chain,
                    }
                elif mode == "manual_override":
                    req_target = str(sealed_input.get("requested_target") or "")
                    if sealed_plan.get("intent") != "manual_override" or sealed_plan.get("primary_target") != req_target:
                        replay_errs.append(
                            f"Manual override plan mismatch (requested={req_target!r}, plan={sealed_plan.get('primary_target')!r})"
                        )
                    replay_info = {
                        "mode": mode,
                        "weights_sha256_verified": True,
                        "weights_sha256": verified_sha,
                        "param_count": param_count,
                        "recorded_frank_intent": rec_pred.get("intent"),
                        "replayed_frank_intent": replayed_pred["intent"],
                        "recorded_confidence": rec_pred.get("confidence"),
                        "replayed_confidence": replayed_pred["confidence"],
                        "max_prob_delta": max_prob_delta,
                        "recorded_primary_target": sealed_plan.get("primary_target"),
                        "replayed_primary_target": req_target,
                        "recorded_hardware_guard": sealed_plan.get("hardware_guard"),
                        "replayed_hardware_guard": "manual_override",
                    }
                else:
                    replay_errs.append(f"Unknown planning mode: {mode!r}")
            except Exception as exc:
                replay_errs.append(f"Neural router replay failed: {exc}")

    if replay_errs:
        errors.extend(replay_errs)
        checks["deterministic_neural_router_replay"] = {"passed": False, "detail": "; ".join(replay_errs)}
    else:
        checks["deterministic_neural_router_replay"] = {
            "passed": True,
            "detail": (
                f"Re-executed {replay_info.get('param_count', 0)}-param Frank-v1 float64 forward pass "
                f"(Δprob={replay_info.get('max_prob_delta', 0.0):.6f}) -> {replay_info.get('replayed_primary_target')}"
            ),
        }

    # ── Check 6: Ledger-Enforced HITL Gate, Stage Grammar & Envelope Status Proof
    gate_errs: List[str] = []
    require_gate = bool(
        capsule.get("require_gate")
        or sealed_input.get("require_gate")
        or sealed_plan.get("require_gate")
        or any(c.get("stage") == CapsuleStage.LEDGER_GATE_OPENED.value for c in checkpoints)
    )
    open_idx: Optional[int] = None
    approve_idx: Optional[int] = None
    reject_idx: Optional[int] = None
    drain_idx: Optional[int] = None
    resume_indices: List[int] = []
    output_indices: List[int] = []

    for idx, c in enumerate(checkpoints):
        stg = c.get("stage")
        if idx >= 2 and stg in (CapsuleStage.SEALED_INPUT.value, CapsuleStage.SEALED_PLAN.value):
            gate_errs.append(f"Step {idx}: {stg} cannot appear after step 1")
        elif stg == CapsuleStage.LEDGER_GATE_OPENED.value:
            if open_idx is not None:
                gate_errs.append("Duplicate LEDGER_GATE_OPENED checkpoints")
            open_idx = idx
        elif stg == CapsuleStage.LEDGER_GATE_APPROVED.value:
            if approve_idx is not None:
                gate_errs.append("Duplicate LEDGER_GATE_APPROVED checkpoints")
            approve_idx = idx
        elif stg == CapsuleStage.LEDGER_GATE_REJECTED.value:
            if reject_idx is not None:
                gate_errs.append("Duplicate LEDGER_GATE_REJECTED checkpoints")
            reject_idx = idx
        elif stg == CapsuleStage.DRAIN_PAUSED.value:
            if drain_idx is not None:
                gate_errs.append("Duplicate DRAIN_PAUSED checkpoints")
            drain_idx = idx
        elif stg == CapsuleStage.CHECKPOINT_RESUMED.value:
            resume_indices.append(idx)
        elif stg == CapsuleStage.SEALED_OUTPUT.value:
            output_indices.append(idx)
            op_pay = c.get("payload") or {}
            prev_txt = str(op_pay.get("output_preview") or "")
            if op_pay.get("output_sha256") != sha256_hex(prev_txt):
                gate_errs.append("SEALED_OUTPUT output_sha256 does not match output_preview")
            out_st = op_pay.get("status")
            if out_st not in ("COMPLETE", "FAILED"):
                gate_errs.append(f"SEALED_OUTPUT has invalid status={out_st!r}")
            elif op_pay.get("executed") is not (out_st == "COMPLETE"):
                gate_errs.append("SEALED_OUTPUT executed flag does not match SEALED_OUTPUT status")

    if len(output_indices) > 1:
        gate_errs.append("Multiple SEALED_OUTPUT checkpoints detected")
    if output_indices and output_indices[0] != len(checkpoints) - 1:
        gate_errs.append("SEALED_OUTPUT must be the terminal checkpoint in the chain")
    if reject_idx is not None and reject_idx != len(checkpoints) - 1:
        gate_errs.append("LEDGER_GATE_REJECTED must be the terminal checkpoint in the chain")
    if len(resume_indices) > 1:
        gate_errs.append("Multiple CHECKPOINT_RESUMED checkpoints detected")

    if approve_idx is not None and reject_idx is not None:
        gate_errs.append("Conflicting LEDGER_GATE_APPROVED and LEDGER_GATE_REJECTED in same capsule")

    plan_hash = str(checkpoints[1].get("checkpoint_hash") or "")
    if drain_idx is not None:
        drain_pay = checkpoints[drain_idx].get("payload") or {}
        if drain_pay.get("plan_checkpoint_hash") != plan_hash:
            gate_errs.append("DRAIN_PAUSED plan_checkpoint_hash does not bind to SEALED_PLAN")
        if output_indices:
            if not resume_indices or not (drain_idx < resume_indices[0] < output_indices[0]):
                gate_errs.append("Drain bypass detected: SEALED_OUTPUT recorded without CHECKPOINT_RESUMED after DRAIN_PAUSED")

    if (approve_idx is not None or reject_idx is not None) and open_idx is None:
        gate_errs.append("Gate decision checkpoint exists without LEDGER_GATE_OPENED")

    if require_gate:
        if open_idx is None:
            gate_errs.append("Gate bypass detected: require_gate=true but LEDGER_GATE_OPENED is missing")
        else:
            open_chk = checkpoints[open_idx]
            open_pay = open_chk.get("payload") or {}
            open_chk_hash = str(open_chk.get("checkpoint_hash") or "")
            open_ledger_hash = str((open_chk.get("ledger_anchor") or {}).get("event_hash") or "")
            expected_gate_id = str(open_pay.get("gate_id") or "")
            if not expected_gate_id:
                gate_errs.append("LEDGER_GATE_OPENED missing non-empty gate_id")
            if str(capsule.get("gate_id") or "") != expected_gate_id:
                gate_errs.append("Envelope gate_id does not match LEDGER_GATE_OPENED gate_id")
            if open_pay.get("plan_checkpoint_hash") != plan_hash:
                gate_errs.append("LEDGER_GATE_OPENED plan_checkpoint_hash does not bind to SEALED_PLAN")

            if approve_idx is not None:
                if approve_idx <= open_idx:
                    gate_errs.append("LEDGER_GATE_APPROVED appears before LEDGER_GATE_OPENED")
                app_pay = checkpoints[approve_idx].get("payload") or {}
                if (
                    app_pay.get("decision") != "APPROVED"
                    or app_pay.get("gate_id") != expected_gate_id
                    or app_pay.get("gate_open_checkpoint_hash") != open_chk_hash
                    or app_pay.get("gate_open_ledger_hash") != open_ledger_hash
                    or app_pay.get("plan_checkpoint_hash") != plan_hash
                ):
                    gate_errs.append("LEDGER_GATE_APPROVED cryptographic binding mismatch")

            if reject_idx is not None:
                if reject_idx <= open_idx:
                    gate_errs.append("LEDGER_GATE_REJECTED appears before LEDGER_GATE_OPENED")
                rej_pay = checkpoints[reject_idx].get("payload") or {}
                if (
                    rej_pay.get("decision") != "REJECTED"
                    or rej_pay.get("gate_id") != expected_gate_id
                    or rej_pay.get("gate_open_checkpoint_hash") != open_chk_hash
                    or rej_pay.get("gate_open_ledger_hash") != open_ledger_hash
                    or rej_pay.get("plan_checkpoint_hash") != plan_hash
                ):
                    gate_errs.append("LEDGER_GATE_REJECTED cryptographic binding mismatch")
                if output_indices:
                    gate_errs.append("Gate violation: SEALED_OUTPUT exists on a REJECTED gate run")

            if output_indices:
                out_idx = output_indices[0]
                if approve_idx is None or not (open_idx < approve_idx < out_idx):
                    gate_errs.append(
                        "Gate bypass detected: SEALED_OUTPUT sealed without prior LEDGER_GATE_APPROVED"
                    )
                elif not resume_indices or not (approve_idx < resume_indices[0] < out_idx):
                    gate_errs.append(
                        "Gate bypass detected: SEALED_OUTPUT sealed without CHECKPOINT_RESUMED after LEDGER_GATE_APPROVED"
                    )

    # Verify top-level envelope `status` matches the terminal state proven by the checkpoint chain!
    last_chk = checkpoints[-1]
    last_stage = last_chk.get("stage")
    if last_stage == CapsuleStage.SEALED_OUTPUT.value:
        expected_status = str((last_chk.get("payload") or {}).get("status") or "COMPLETE")
    elif last_stage == CapsuleStage.LEDGER_GATE_REJECTED.value:
        expected_status = CapsuleRunStatus.GATE_REJECTED.value
    elif last_stage == CapsuleStage.LEDGER_GATE_APPROVED.value:
        expected_status = CapsuleRunStatus.GATE_APPROVED.value
    elif last_stage == CapsuleStage.LEDGER_GATE_OPENED.value:
        expected_status = CapsuleRunStatus.AWAITING_GATE.value
    elif last_stage == CapsuleStage.DRAIN_PAUSED.value:
        expected_status = CapsuleRunStatus.PAUSED_DRAIN.value
    else:
        expected_status = CapsuleRunStatus.RUNNING.value

    if capsule.get("status") != expected_status:
        gate_errs.append(
            f"Envelope status forgery: capsule claims status={capsule.get('status')!r}, "
            f"but verified checkpoint chain state is {expected_status!r}"
        )

    if gate_errs:
        errors.extend(gate_errs)
        checks["ledger_gate_enforcement_proof"] = {"passed": False, "detail": "; ".join(gate_errs)}
    else:
        if require_gate:
            gate_state = (
                "APPROVED & bound before output"
                if approve_idx is not None
                else ("REJECTED (execution halted)" if reject_idx is not None else "OPEN (awaiting operator decision)")
            )
            checks["ledger_gate_enforcement_proof"] = {
                "passed": True,
                "detail": f"Ledger HITL Gate & status={expected_status} verified ({gate_state})",
            }
        else:
            checks["ledger_gate_enforcement_proof"] = {
                "passed": True,
                "detail": f"Direct policy & status={expected_status} verified; output digest intact",
            }

    all_passed = all(bool(v.get("passed")) for v in checks.values()) and not errors
    return {
        "valid": all_passed,
        "schema": schema,
        "op_id": op_id,
        "status": capsule.get("status"),
        "verification_ms": round((time.perf_counter() - t0) * 1000.0, 3),
        "merkle_root_expected": merkle_expected,
        "merkle_root_computed": merkle_computed,
        "checks": checks,
        "replay": replay_info,
        "errors": errors,
    }


def verify_against_local_ledger(capsule: Dict[str, Any], ledger: ImmutableLedger) -> Dict[str, Any]:
    """Host-side check confirming all capsule anchors exist AND are untruncated in `ImmutableLedger`."""
    base_report = verify_proof_capsule(capsule)
    host_check = ledger.verify()
    host_errs: List[str] = []
    if not host_check.get("valid"):
        host_errs.append(f"Local ImmutableLedger chain invalid: {host_check.get('reason')}")
    else:
        conn = sqlite3.connect(str(ledger.db_path), timeout=10.0)
        try:
            conn.row_factory = sqlite3.Row
            cap_chks = [c for c in (capsule.get("checkpoints") or []) if isinstance(c, dict)]
            for chk in cap_chks:
                anc = chk.get("ledger_anchor") or {}
                row = conn.execute(
                    "SELECT seq, previous_hash, payload_json, event_hash FROM control_plane_ledger WHERE event_id = ?",
                    (str(anc.get("event_id") or ""),),
                ).fetchone()
                if not row:
                    host_errs.append(f"Anchor {anc.get('event_id')} not found in local ImmutableLedger")
                    continue
                if (
                    int(row["seq"]) != anc.get("seq")
                    or str(row["event_hash"]) != anc.get("event_hash")
                    or str(row["previous_hash"]) != anc.get("previous_hash")
                ):
                    host_errs.append(f"Anchor {anc.get('event_id')} does not match local ImmutableLedger row")

            op_id_str = str(capsule.get("op_id") or "")
            if op_id_str:
                all_op_evts = CapsuleEngine._fetch_ledger_op_checkpoints_on_conn(conn, op_id_str)
                if len(all_op_evts) != len(cap_chks):
                    host_errs.append(
                        f"Truncated or incomplete capsule: local ImmutableLedger has {len(all_op_evts)} "
                        f"checkpoint event(s) for '{op_id_str}', capsule presents {len(cap_chks)}"
                    )
                else:
                    for idx, (l_seq, l_eid, l_ehash, _) in enumerate(all_op_evts):
                        anc = cap_chks[idx].get("ledger_anchor") or {}
                        if anc.get("seq") != l_seq or anc.get("event_id") != l_eid or anc.get("event_hash") != l_ehash:
                            host_errs.append(
                                f"Step {idx} anchor sequence/id mismatch against local ImmutableLedger"
                            )
        finally:
            conn.close()

    base_report["checks"]["local_ledger_membership"] = {
        "passed": len(host_errs) == 0,
        "detail": (
            "All anchors present & complete (untruncated) in local SQLite ImmutableLedger"
            if not host_errs
            else "; ".join(host_errs)
        ),
    }
    if host_errs:
        base_report["valid"] = False
        base_report["errors"].extend(host_errs)
    return base_report


# =====================================================================
# 6. STANDALONE THIRD-PARTY CLI VERIFIER
# =====================================================================


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -B -m src.memoryos.carbon_capsule",
        description="Zero-Trust Third-Party Verifier for Jupiter Studio .jproof.json Capsules",
    )
    sub = parser.add_subparsers(dest="cmd")
    ver_p = sub.add_parser("verify", help="Verify a .jproof.json capsule offline without trusting Jupiter")
    ver_p.add_argument("capsule_file", help="Path to exported .jproof.json file")
    ver_p.add_argument("--json", action="store_true", help="Emit machine-readable JSON report")

    args = parser.parse_args(list(argv) if argv is not None else None)
    if args.cmd != "verify":
        parser.print_help()
        return 2

    fpath = Path(args.capsule_file)
    if not fpath.is_file():
        print(f"[ERROR] Capsule file not found: {fpath}", file=sys.stderr)
        return 2

    try:
        doc = json.loads(fpath.read_text(encoding="utf-8"))
    except Exception as exc:
        print(f"[ERROR] Invalid JSON in {fpath}: {exc}", file=sys.stderr)
        return 2

    rep = verify_proof_capsule(doc)
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        verdict = "PASS (MATHEMATICALLY VERIFIED)" if rep["valid"] else "FAIL (TAMPERING OR INVALID PROOF)"
        print("=" * 68)
        print(f"Jupiter Carbon Capsule Zero-Trust Verifier -> {verdict}")
        print("=" * 68)
        print(f"Op ID         : {rep.get('op_id')}")
        print(f"Merkle Root   : {rep.get('merkle_root_computed')}")
        print(f"Verify Time   : {rep.get('verification_ms')} ms (0 MB GPU VRAM, zero network/DB)")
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
