"""
Neural Trace: Glass Box telemetry for all routing, memory, and model decisions.

Every decision in Jupiter Studio is captured as a TraceEvent:
- When Frank-v1 makes a routing choice
- When memory is retrieved
- When a model is selected
- When cost/latency is measured

This module provides the middleware to capture, persist, and visualize these traces.
"""

from __future__ import annotations

import json
import sqlite3
import threading
import time
import uuid
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional

DEFAULT_TRACE_DB = Path(__file__).resolve().parents[2] / "QuietAdvisorDB.sqlite"


@dataclass
class TraceEvent:
    """Atomic tracing unit. Every decision emits one of these."""

    trace_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    timestamp_ms: float = field(default_factory=time.time)
    event_type: str = ""  # "ROUTER_DECISION", "MEMORY_RETRIEVE", "MODEL_SELECT", etc.
    actor: str = ""  # "Frank-v1", "d3_router", "SpeculativeOffloadNet", etc.
    
    # What was decided
    decision: str = ""  # e.g., "gemini-argon", "ollama:qwen2.5-coder", "local"
    
    # Why it was decided
    reasoning: List[str] = field(default_factory=list)  # ["Lowest cost", "High confidence", "Local VRAM 0MB"]
    
    # Context
    memory_hits: int = 0  # How many memory chunks were retrieved
    memory_tables: List[str] = field(default_factory=list)  # ["episodic", "semantic"]
    
    # Measured outcomes
    latency_ms: float = 0.0
    cost_usd: float = 0.0
    storage_tier: Optional[int] = None  # 0-4 from hardware fabric
    storage_mount: Optional[str] = None  # "I:", "C:", etc.
    
    # Metadata
    session_id: Optional[str] = None
    model_used: Optional[str] = None
    tokens_in: int = 0
    tokens_out: int = 0
    success: bool = True
    error_msg: Optional[str] = None
    
    # Parent trace (for nested decisions)
    parent_trace_id: Optional[str] = None

    def to_json(self) -> str:
        """Serialize to JSON for storage and UI."""
        data = asdict(self)
        data["timestamp_iso"] = datetime.fromtimestamp(self.timestamp_ms).isoformat()
        return json.dumps(data)

    @staticmethod
    def from_json(json_str: str) -> TraceEvent:
        """Deserialize from JSON."""
        data = json.loads(json_str)
        # Remove computed field
        data.pop("timestamp_iso", None)
        return TraceEvent(**data)


class NeuralTracer:
    """Singleton trace aggregator and persistence layer."""

    def __init__(self, db_path: Path = DEFAULT_TRACE_DB):
        self.db_path = Path(db_path)
        self.session_id = str(uuid.uuid4())[:8]
        self._lock = threading.RLock()
        self.conn: Optional[sqlite3.Connection] = None
        self._active_traces: Dict[str, TraceEvent] = {}  # In-memory cache for current session
        self._init_db()

    def _init_db(self) -> None:
        """Create trace_log table if it doesn't exist."""
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with self._lock:
            self.conn = sqlite3.connect(str(self.db_path), timeout=10.0, check_same_thread=False)
            self.conn.execute("PRAGMA journal_mode=WAL;")
            self.conn.execute("PRAGMA busy_timeout=5000;")
            self.conn.execute("PRAGMA synchronous=NORMAL;")

            self.conn.execute(
                """
                CREATE TABLE IF NOT EXISTS trace_log (
                    trace_id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    timestamp_ms REAL NOT NULL,
                    event_type TEXT NOT NULL,
                    actor TEXT NOT NULL,
                    decision TEXT,
                    reasoning TEXT,  -- JSON array
                    memory_hits INTEGER DEFAULT 0,
                    memory_tables TEXT,  -- JSON array
                    latency_ms REAL DEFAULT 0.0,
                    cost_usd REAL DEFAULT 0.0,
                    storage_tier INTEGER,
                    storage_mount TEXT,
                    model_used TEXT,
                    tokens_in INTEGER DEFAULT 0,
                    tokens_out INTEGER DEFAULT 0,
                    success BOOLEAN DEFAULT 1,
                    error_msg TEXT,
                    parent_trace_id TEXT,
                    full_trace TEXT NOT NULL,  -- Complete TraceEvent as JSON
                    created_at TEXT NOT NULL
                )
                """
            )

            self.conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_trace_session ON trace_log(session_id);
                """
            )
            self.conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_trace_timestamp ON trace_log(timestamp_ms DESC);
                """
            )
            self.conn.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_trace_actor ON trace_log(actor);
                """
            )

            self.conn.commit()

    def emit(self, event: TraceEvent) -> str:
        """Record a trace event. Returns trace_id."""
        with self._lock:
            if self.conn is None:
                self._init_db()
            event.session_id = self.session_id

            # Store in active traces (for real-time UI)
            self._active_traces[event.trace_id] = event

            # Persist to database
            created_at = datetime.fromtimestamp(event.timestamp_ms).isoformat()
            self.conn.execute(
                """
                INSERT INTO trace_log (
                    trace_id, session_id, timestamp_ms, event_type, actor, decision,
                    reasoning, memory_hits, memory_tables, latency_ms, cost_usd,
                    storage_tier, storage_mount, model_used, tokens_in, tokens_out,
                    success, error_msg, parent_trace_id, full_trace, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    event.trace_id,
                    event.session_id,
                    event.timestamp_ms,
                    event.event_type,
                    event.actor,
                    event.decision,
                    json.dumps(event.reasoning),
                    event.memory_hits,
                    json.dumps(event.memory_tables),
                    event.latency_ms,
                    event.cost_usd,
                    event.storage_tier,
                    event.storage_mount,
                    event.model_used,
                    event.tokens_in,
                    event.tokens_out,
                    1 if event.success else 0,
                    event.error_msg,
                    event.parent_trace_id,
                    event.to_json(),
                    created_at,
                ),
            )
            self.conn.commit()
            return event.trace_id

    def get_session_traces(self, limit: int = 100) -> List[TraceEvent]:
        """Retrieve all traces from current session, ordered by timestamp (newest first)."""
        with self._lock:
            if self.conn is None:
                return []
            cursor = self.conn.execute(
                """
                SELECT full_trace FROM trace_log
                WHERE session_id = ?
                ORDER BY timestamp_ms DESC
                LIMIT ?
                """,
                (self.session_id, limit),
            )
            return [TraceEvent.from_json(row[0]) for row in cursor.fetchall()]

    def get_traces_by_actor(self, actor: str, limit: int = 50) -> List[TraceEvent]:
        """Get all traces from a specific actor (e.g., 'Frank-v1')."""
        with self._lock:
            if self.conn is None:
                return []
            cursor = self.conn.execute(
                """
                SELECT full_trace FROM trace_log
                WHERE actor = ?
                ORDER BY timestamp_ms DESC
                LIMIT ?
                """,
                (actor, limit),
            )
            return [TraceEvent.from_json(row[0]) for row in cursor.fetchall()]

    def get_traces_by_type(self, event_type: str, limit: int = 50) -> List[TraceEvent]:
        """Get all traces of a specific event type (e.g., 'ROUTER_DECISION')."""
        with self._lock:
            if self.conn is None:
                return []
            cursor = self.conn.execute(
                """
                SELECT full_trace FROM trace_log
                WHERE event_type = ?
                ORDER BY timestamp_ms DESC
                LIMIT ?
                """,
                (event_type, limit),
            )
            return [TraceEvent.from_json(row[0]) for row in cursor.fetchall()]

    def get_active_traces(self, count: int = 10) -> List[TraceEvent]:
        """Return the most recent in-memory traces (for real-time UI sidebar)."""
        with self._lock:
            sorted_traces = sorted(
                self._active_traces.values(),
                key=lambda t: t.timestamp_ms,
                reverse=True,
            )
            return sorted_traces[:count]

    def stats(self) -> Dict[str, Any]:
        """Return Glass Box statistics for the current session."""
        with self._lock:
            if self.conn is None:
                return {
                    "session_id": self.session_id,
                    "total_traces": 0,
                    "unique_actors": 0,
                    "avg_latency_ms": 0.0,
                    "total_cost_usd": 0.0,
                    "successful_traces": 0,
                    "failed_traces": 0,
                    "total_tokens_in": 0,
                    "total_tokens_out": 0,
                }
            cursor = self.conn.execute(
                """
                SELECT
                    COUNT(*) as total_traces,
                    COUNT(DISTINCT actor) as unique_actors,
                    AVG(latency_ms) as avg_latency_ms,
                    SUM(cost_usd) as total_cost_usd,
                    SUM(CASE WHEN success = 1 THEN 1 ELSE 0 END) as successful_traces,
                    SUM(CASE WHEN success = 0 THEN 1 ELSE 0 END) as failed_traces,
                    SUM(tokens_in) as total_tokens_in,
                    SUM(tokens_out) as total_tokens_out
                FROM trace_log
                WHERE session_id = ?
                """,
                (self.session_id,),
            )
            row = cursor.fetchone()
            return {
                "session_id": self.session_id,
                "total_traces": row[0] or 0,
                "unique_actors": row[1] or 0,
                "avg_latency_ms": round(row[2] or 0.0, 2),
                "total_cost_usd": round(row[3] or 0.0, 6),
                "successful_traces": row[4] or 0,
                "failed_traces": row[5] or 0,
                "total_tokens_in": row[6] or 0,
                "total_tokens_out": row[7] or 0,
            }

    def close(self) -> None:
        """Cleanly close database connection."""
        with self._lock:
            if self.conn:
                self.conn.close()
                self.conn = None


# Global singleton instance
_tracer_instance: Optional[NeuralTracer] = None
_TRACER_LOCK = threading.Lock()


def get_tracer(db_path: Path = DEFAULT_TRACE_DB) -> NeuralTracer:
    """Get or create global tracer singleton."""
    global _tracer_instance
    target_path = Path(db_path)
    with _TRACER_LOCK:
        if _tracer_instance is None:
            _tracer_instance = NeuralTracer(db_path=target_path)
        elif target_path != DEFAULT_TRACE_DB and _tracer_instance.db_path != target_path:
            _tracer_instance.close()
            _tracer_instance = NeuralTracer(db_path=target_path)
        return _tracer_instance


if __name__ == "__main__":
    # Demo: Show how tracing works
    tracer = get_tracer()
    
    # Simulate a router decision
    event1 = TraceEvent(
        event_type="ROUTER_DECISION",
        actor="Frank-v1",
        decision="gemini-argon",
        reasoning=["Lowest cost", "High context requirement"],
        memory_hits=3,
        memory_tables=["episodic", "semantic"],
        latency_ms=0.47,
        cost_usd=0.00128,
        storage_tier=3,
        storage_mount="I:",
        model_used="gemini-argon",
    )
    tracer.emit(event1)
    
    # Simulate memory retrieval
    event2 = TraceEvent(
        event_type="MEMORY_RETRIEVE",
        actor="MemoryVault",
        decision="3 chunks retrieved",
        reasoning=["Semantic match > 0.8", "Episodic recency"],
        memory_hits=3,
        latency_ms=24.5,
        storage_tier=2,
        storage_mount="I:",
        parent_trace_id=event1.trace_id,
    )
    tracer.emit(event2)
    
    # Print stats
    stats = tracer.stats()
    print("Glass Box Telemetry:")
    print(json.dumps(stats, indent=2))
    
    # Print traces
    print("\nRecent Traces:")
    for trace in tracer.get_session_traces(limit=5):
        print(f"  [{trace.timestamp_ms:.0f}] {trace.actor} → {trace.decision}")
