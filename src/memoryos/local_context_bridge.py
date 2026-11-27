import hashlib
import json
import math
import os
import sqlite3
import struct
import time
import urllib.request
from contextlib import closing
from pathlib import Path
from typing import Any, Dict, List, Tuple

OLLAMA_EMBED_URL = "http://127.0.0.1:11434/api/embeddings"
EMBED_MODEL = "nomic-embed-text"
_REPO_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_DB_PATH = _REPO_ROOT / "QuietAdvisorDB.sqlite"
DEFAULT_MANIFEST_PATH = _REPO_ROOT / "workspace_manifest.json"


class LocalContextBridge:
    def __init__(
        self,
        manifest_path: Path = DEFAULT_MANIFEST_PATH,
        db_path: Path = DEFAULT_DB_PATH,
    ):
        self.manifest_path = Path(manifest_path).resolve()
        self.db_path = Path(db_path).resolve()
        self.manifest = self._load_manifest()
        self.allowed_roots = [
            Path(p).resolve() for p in self.manifest.get("allowed_workspaces", [])
        ]
        self._init_db()

    def _load_manifest(self) -> Dict[str, Any]:
        if not self.manifest_path.exists():
            raise FileNotFoundError(f"Manifest missing: {self.manifest_path}")
        with open(self.manifest_path, "r", encoding="utf-8-sig") as f:
            return json.load(f)

    def _init_db(self) -> None:
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(self.db_path, timeout=20.0)) as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute("PRAGMA busy_timeout=5000;")
            conn.execute("PRAGMA synchronous=NORMAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workspace_files (
                    file_path TEXT PRIMARY KEY,
                    sha256 TEXT NOT NULL,
                    last_indexed REAL NOT NULL
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS workspace_chunks (
                    chunk_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    file_path TEXT NOT NULL,
                    chunk_index INTEGER NOT NULL,
                    content TEXT NOT NULL,
                    embedding BLOB NOT NULL,
                    FOREIGN KEY(file_path) REFERENCES workspace_files(file_path) ON DELETE CASCADE
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_chunks_file ON workspace_chunks(file_path);"
            )
            conn.commit()

    def _is_path_allowed(self, target: Path) -> bool:
        resolved = target.resolve()
        for root in self.allowed_roots:
            if resolved == root or root in resolved.parents:
                return True
        return False

    def _get_cpu_embedding(self, text: str) -> List[float]:
        host = os.getenv("OLLAMA_HOST", "").strip().rstrip("/")
        embed_url = f"{host}/api/embeddings" if host else OLLAMA_EMBED_URL
        payload = json.dumps(
            {
                "model": EMBED_MODEL,
                "prompt": text,
                "options": {
                    "num_gpu": 0,
                    "num_thread": 4,
                },
            }
        ).encode("utf-8")

        req = urllib.request.Request(
            embed_url,
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return data["embedding"]

    @staticmethod
    def _pack_vector(vec: List[float]) -> bytes:
        return struct.pack(f"{len(vec)}f", *vec)

    @staticmethod
    def _unpack_vector(blob: bytes) -> Tuple[float, ...]:
        count = len(blob) // 4
        return struct.unpack(f"{count}f", blob)

    @staticmethod
    def _cosine_similarity(a: Tuple[float, ...], b: Tuple[float, ...]) -> float:
        if not a or not b or len(a) != len(b):
            return 0.0
        dot = sum(x * y for x, y in zip(a, b))
        norm_a = math.sqrt(sum(x * x for x in a))
        norm_b = math.sqrt(sum(y * y for y in b))
        if norm_a == 0.0 or norm_b == 0.0:
            return 0.0
        return dot / (norm_a * norm_b)

    @staticmethod
    def _chunk_text(text: str, chunk_size: int = 1200, overlap: int = 200) -> List[str]:
        chunks = []
        start = 0
        length = len(text)
        while start < length:
            end = min(start + chunk_size, length)
            chunks.append(text[start:end])
            if end == length:
                break
            start = max(end - overlap, start + 1)
        return chunks

    def index_workspaces(self) -> Dict[str, Any]:
        t0 = time.perf_counter()
        allowed_exts = set(self.manifest.get("allowed_extensions", []))
        ignored_dirs = set(self.manifest.get("ignored_dirs", []))
        max_bytes = self.manifest.get("max_file_size_kb", 512) * 1024

        indexed_count = 0
        skipped_count = 0

        with closing(sqlite3.connect(self.db_path, timeout=20.0)) as conn:
            conn.execute("PRAGMA busy_timeout=5000;")
            conn.execute("PRAGMA foreign_keys = ON;")
            conn.execute("PRAGMA synchronous=NORMAL;")

            for root in self.allowed_roots:
                if not root.exists():
                    continue

                for dirpath, dirnames, filenames in os.walk(root):
                    dirnames[:] = [d for d in dirnames if d not in ignored_dirs]

                    for fname in filenames:
                        fpath = Path(dirpath) / fname
                        if not self._is_path_allowed(fpath):
                            continue
                        if fpath.suffix.lower() not in allowed_exts:
                            continue
                        try:
                            fsize = fpath.stat().st_size
                            if fsize > max_bytes or fsize == 0:
                                skipped_count += 1
                                continue
                        except OSError:
                            skipped_count += 1
                            continue

                        print(f"  Indexing {fpath.name}...")
                        try:
                            raw_bytes = fpath.read_bytes()
                        except (OSError, IOError) as e:
                            print(f"    [SKIP] Cannot read: {e}")
                            skipped_count += 1
                            continue

                        file_hash = hashlib.sha256(raw_bytes).hexdigest()
                        str_path = str(fpath.resolve())

                        try:
                            row = conn.execute(
                                "SELECT sha256 FROM workspace_files WHERE file_path = ?",
                                (str_path,),
                            ).fetchone()

                            if row and row[0] == file_hash:
                                skipped_count += 1
                                continue
                        except sqlite3.OperationalError:
                            # DB locked, skip this file
                            skipped_count += 1
                            continue

                        text = raw_bytes.decode("utf-8", errors="ignore")
                        chunks = self._chunk_text(text)

                        try:
                            conn.execute(
                                "DELETE FROM workspace_files WHERE file_path = ?",
                                (str_path,),
                            )
                            conn.execute(
                                "INSERT INTO workspace_files (file_path, sha256, last_indexed) VALUES (?, ?, ?)",
                                (str_path, file_hash, time.time()),
                            )

                            for idx, chunk in enumerate(chunks):
                                vec = self._get_cpu_embedding(chunk)
                                blob = self._pack_vector(vec)
                                conn.execute(
                                    """
                                    INSERT INTO workspace_chunks (file_path, chunk_index, content, embedding)
                                    VALUES (?, ?, ?, ?)
                                    """,
                                    (str_path, idx, chunk, blob),
                                )
                            conn.commit()
                            indexed_count += 1
                        except sqlite3.OperationalError as e:
                            print(f"    [RETRY] {e}")
                            conn.rollback()
                            skipped_count += 1

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        return {
            "files_indexed": indexed_count,
            "files_unchanged_or_skipped": skipped_count,
            "elapsed_ms": elapsed_ms,
            "vram_mb": 0.0,
        }

    def query(self, prompt: str, top_k: int = 3) -> Dict[str, Any]:
        t0 = time.perf_counter()
        query_vec = tuple(self._get_cpu_embedding(prompt))

        scored: List[Tuple[float, str, int, str]] = []
        with closing(sqlite3.connect(self.db_path, timeout=20.0)) as conn:
            conn.execute("PRAGMA busy_timeout=5000;")
            cursor = conn.execute(
                "SELECT file_path, chunk_index, content, embedding FROM workspace_chunks"
            )
            for file_path, chunk_index, content, blob in cursor:
                vec = self._unpack_vector(blob)
                score = self._cosine_similarity(query_vec, vec)
                scored.append((score, file_path, chunk_index, content))

        scored.sort(key=lambda x: x[0], reverse=True)
        top_hits = scored[:top_k]

        elapsed_ms = round((time.perf_counter() - t0) * 1000, 2)
        est_tokens = sum(len(hit[3]) // 4 for hit in top_hits)

        return {
            "results": [
                {
                    "score": round(score, 4),
                    "source": fpath,
                    "chunk_index": cidx,
                    "content": content,
                }
                for score, fpath, cidx, content in top_hits
            ],
            "glass_box_trace": {
                "sources": list({hit[1] for hit in top_hits}),
                "chunks_retrieved": len(top_hits),
                "retrieval_time_ms": elapsed_ms,
                "estimated_token_cost": est_tokens,
                "gpu_vram_mb": 0.0,
            },
        }


if __name__ == "__main__":
    bridge = LocalContextBridge()
    print("[1/2] Indexing workspace on CPU (0 MB VRAM)...")
    stats = bridge.index_workspaces()
    print("Index Stats:", json.dumps(stats, indent=2))

    if stats["files_indexed"] > 0:
        print("\n[2/2] Running Glass Box test query...")
        res = bridge.query("How does Frank-v1 route prompts and enforce the spend lock?")
        print("Glass Box Trace:", json.dumps(res["glass_box_trace"], indent=2))
        for hit in res["results"]:
            print(f"\n--- {hit['source']} (chunk {hit['chunk_index']}, score={hit['score']}) ---")
            print(hit["content"][:300] + "...")
    else:
        print("[NOTICE] No files indexed. Database is ready.")
