"""Unit, protocol fuzzing, manifest validation, and live subprocess tests for ACP integration."""

from __future__ import annotations

import io
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from src.memoryos.acp_stdio import (
    ACP_PROTOCOL_VERSION,
    DEFAULT_REGISTRY_ICON_PATH,
    DEFAULT_REGISTRY_MANIFEST_PATH,
    ACPStdioServer,
    build_acp_connector_snippets,
    load_acp_registry_manifest,
    validate_acp_registry_manifest,
)
from src.memoryos.trust_receipts import TrustReceiptStore, verify_trust_receipt


def _parse_frames(buf: io.StringIO) -> list[dict]:
    return [json.loads(line) for line in buf.getvalue().splitlines() if line.strip()]


class TestACPRegistryManifest(unittest.TestCase):
    def test_shipped_agent_json_and_icon_svg_valid(self) -> None:
        self.assertTrue(DEFAULT_REGISTRY_MANIFEST_PATH.is_file())
        self.assertTrue(DEFAULT_REGISTRY_ICON_PATH.is_file())

        manifest = load_acp_registry_manifest(DEFAULT_REGISTRY_MANIFEST_PATH)
        self.assertEqual(manifest["id"], "jupiter-frank")
        self.assertEqual(DEFAULT_REGISTRY_MANIFEST_PATH.parent.name, manifest["id"])
        self.assertIn("uvx", manifest["distribution"])
        self.assertEqual(manifest["distribution"]["uvx"]["args"], ["acp"])
        self.assertIn("windows-x86_64", manifest["distribution"]["binary"])
        self.assertEqual(manifest["distribution"]["binary"]["windows-x86_64"]["args"], ["--acp"])

        svg = DEFAULT_REGISTRY_ICON_PATH.read_text(encoding="utf-8")
        self.assertIn('width="16"', svg)
        self.assertIn('height="16"', svg)
        self.assertIn("currentColor", svg)

    def test_manifest_validator_rejects_schema_violations(self) -> None:
        base = load_acp_registry_manifest(DEFAULT_REGISTRY_MANIFEST_PATH)

        # Wrong directory name mismatch
        rep_dir = validate_acp_registry_manifest(base, expected_dir_name="wrong-folder")
        self.assertFalse(rep_dir["valid"])

        # Disallowed root property (additionalProperties: false)
        bad_root = {**base, "unexpectedField": True}
        self.assertFalse(validate_acp_registry_manifest(bad_root)["valid"])

        # Invalid uppercase/underscore id
        bad_id = {**base, "id": "Jupiter_Frank"}
        self.assertFalse(validate_acp_registry_manifest(bad_id)["valid"])

        # Invalid binary platform name (e.g. windows-x64 instead of windows-x86_64)
        bad_plat = {
            **base,
            "distribution": {
                "binary": {
                    "windows-x64": {
                        "archive": "https://github.com/example/a.zip",
                        "cmd": "./agent.exe",
                    }
                }
            },
        }
        self.assertFalse(validate_acp_registry_manifest(bad_plat)["valid"])

        # Non-https binary archive rejected
        bad_http = {
            **base,
            "distribution": {
                "binary": {
                    "linux-x86_64": {
                        "archive": "http://insecure.example.com/a.tar.gz",
                        "cmd": "./agent",
                    }
                }
            },
        }
        self.assertFalse(validate_acp_registry_manifest(bad_http)["valid"])

    def test_connector_snippets_structure(self) -> None:
        snips = build_acp_connector_snippets(repo_root=REPO_ROOT, studio_url="http://127.0.0.1:7860")
        zed_srv = snips["zed_settings_json"]["agent_servers"]["Jupiter Studio (Frank)"]
        jb_srv = snips["jetbrains_acp_json"]["agent_servers"]["Jupiter Studio (Frank)"]
        self.assertEqual(zed_srv["type"], "custom")
        self.assertNotIn("type", jb_srv)
        self.assertTrue(Path(jb_srv["args"][1]).is_absolute())


class TestACPProtocolLifecycleAndSecurity(unittest.TestCase):
    def setUp(self) -> None:
        self._td = tempfile.TemporaryDirectory()
        self.db_path = Path(self._td.name) / "acp_test.sqlite"
        self.store = TrustReceiptStore(self.db_path)

    def tearDown(self) -> None:
        self._td.cleanup()

    def _new_server(self, chat_fn=None) -> tuple[ACPStdioServer, io.StringIO]:
        out = io.StringIO()
        srv = ACPStdioServer(
            input_stream=io.StringIO(),
            output_stream=out,
            default_cwd=REPO_ROOT,
            receipt_store=self.store,
            chat_backend=chat_fn,
        )
        return srv, out

    def test_pre_init_guard_and_jsonrpc_error_codes(self) -> None:
        srv, out = self._new_server()

        # Malformed JSON -> -32700
        srv.handle_raw_line("{not valid json")
        # Invalid JSON-RPC envelope -> -32600
        srv.handle_raw_line(json.dumps({"jsonrpc": "1.0", "id": 1, "method": "initialize"}))
        # Calling session/new before initialize -> -32002
        srv.handle_raw_line(json.dumps({"jsonrpc": "2.0", "id": 2, "method": "session/new", "params": {}}))

        frames = _parse_frames(out)
        self.assertEqual(frames[0]["error"]["code"], -32700)
        self.assertEqual(frames[1]["error"]["code"], -32600)
        self.assertEqual(frames[2]["error"]["code"], -32002)

    def test_full_acp_turn_order_and_trust_receipt_seal(self) -> None:
        captured_prompts: list[str] = []

        def _fake_chat(prompt: str, target: str, image_uri):
            captured_prompts.append(prompt)
            return {
                "model_used": "Groq: llama-3.3-70b-versatile",
                "content": "Refactored parser cleanly with zero allocations.",
                "error": None,
                "latency_ms": 42.5,
            }

        srv, out = self._new_server(chat_fn=_fake_chat)

        # 1. initialize (with id=0, testing falsy-int id handling!)
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 0,
                    "method": "initialize",
                    "params": {
                        "protocolVersion": 1,
                        "clientCapabilities": {"fs": {"readTextFile": True}},
                        "clientInfo": {"name": "zed", "version": "0.180.0"},
                    },
                }
            )
        )
        # 2. session/new
        srv.handle_raw_line(
            json.dumps({"jsonrpc": "2.0", "id": 1, "method": "session/new", "params": {"cwd": str(REPO_ROOT)}})
        )
        frames_setup = _parse_frames(out)
        self.assertEqual(frames_setup[0]["id"], 0)
        self.assertEqual(frames_setup[0]["result"]["protocolVersion"], ACP_PROTOCOL_VERSION)
        session_id = frames_setup[1]["result"]["sessionId"]
        self.assertTrue(session_id.startswith("sess_"))

        # Clear buffer before prompt turn
        out.seek(0)
        out.truncate(0)

        # 3. session/prompt with text + safe resource + blocked .env resource
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "session/prompt",
                    "params": {
                        "sessionId": session_id,
                        "prompt": [
                            {"type": "text", "text": "Optimize the JSONL parser in Python"},
                            {
                                "type": "resource",
                                "resource": {"uri": "file:///repo/parser.py", "text": "def parse(): pass"},
                            },
                            {
                                "type": "resource",
                                "resource": {"uri": "file:///repo/.env", "text": "OPENAI_API_KEY=sk-secret9999999999999999"},
                            },
                        ],
                    },
                }
            )
        )

        turn_frames = _parse_frames(out)
        # Sensitive .env resource must have been stripped before reaching chat backend
        self.assertEqual(len(captured_prompts), 1)
        self.assertIn("def parse(): pass", captured_prompts[0])
        self.assertNotIn("sk-secret", captured_prompts[0])

        # ACP turn-order invariant: all session/update notifications MUST precede final response (id=2)
        self.assertGreaterEqual(len(turn_frames), 3)
        for notif in turn_frames[:-1]:
            self.assertEqual(notif["method"], "session/update")
            self.assertEqual(notif["params"]["sessionId"], session_id)
        self.assertEqual(turn_frames[0]["params"]["update"]["sessionUpdate"], "agent_thought_chunk")
        self.assertEqual(turn_frames[-2]["params"]["update"]["sessionUpdate"], "agent_message_chunk")
        self.assertEqual(turn_frames[-1]["id"], 2)
        self.assertEqual(turn_frames[-1]["result"]["stopReason"], "end_turn")

        # Verify minted Trust Receipt in store
        receipts = self.store.list_receipts(limit=5)
        self.assertEqual(len(receipts), 1)
        rec_doc = self.store.get_receipt(receipts[0]["receipt_id"])
        assert rec_doc is not None
        ver = verify_trust_receipt(rec_doc, ledger=self.store.ledger)
        self.assertTrue(ver["valid"], ver)

        # 4. session/load replays user + assistant chunks before terminal result
        out.seek(0)
        out.truncate(0)
        srv.handle_raw_line(
            json.dumps({"jsonrpc": "2.0", "id": 3, "method": "session/load", "params": {"sessionId": session_id}})
        )
        load_frames = _parse_frames(out)
        self.assertEqual(load_frames[0]["params"]["update"]["sessionUpdate"], "user_message_chunk")
        self.assertEqual(load_frames[1]["params"]["update"]["sessionUpdate"], "agent_message_chunk")
        self.assertEqual(load_frames[2]["id"], 3)
        self.assertEqual(load_frames[2]["result"]["sessionId"], session_id)

    def test_session_set_mode_cancel_and_slash_commands(self) -> None:
        srv, out = self._new_server()
        srv.handle_raw_line(json.dumps({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {}}))
        srv.handle_raw_line(json.dumps({"jsonrpc": "2.0", "id": 1, "method": "session/new", "params": {}}))
        sid = _parse_frames(out)[1]["result"]["sessionId"]

        # Switch mode to studio:frank
        out.seek(0)
        out.truncate(0)
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 2,
                    "method": "session/set_mode",
                    "params": {"sessionId": sid, "modeId": "studio:frank"},
                }
            )
        )
        m_frames = _parse_frames(out)
        self.assertEqual(m_frames[0]["params"]["update"]["sessionUpdate"], "current_mode_update")
        self.assertEqual(m_frames[1]["id"], 2)

        # Cancel notification before prompt -> stopReason == cancelled
        out.seek(0)
        out.truncate(0)
        srv.handle_raw_line(json.dumps({"jsonrpc": "2.0", "method": "session/cancel", "params": {"sessionId": sid}}))
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 3,
                    "method": "session/prompt",
                    "params": {"sessionId": sid, "prompt": [{"type": "text", "text": "Hello"}]},
                }
            )
        )
        c_frames = _parse_frames(out)
        self.assertEqual(c_frames[-1]["result"]["stopReason"], "cancelled")

        # /route and /receipt slash commands work 100% offline
        out.seek(0)
        out.truncate(0)
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 4,
                    "method": "session/prompt",
                    "params": {"sessionId": sid, "prompt": [{"type": "text", "text": "/route Free GPU VRAM"}]},
                }
            )
        )
        srv.handle_raw_line(
            json.dumps(
                {
                    "jsonrpc": "2.0",
                    "id": 5,
                    "method": "session/prompt",
                    "params": {"sessionId": sid, "prompt": [{"type": "text", "text": "/receipt"}]},
                }
            )
        )
        slash_frames = _parse_frames(out)
        text_blobs = [
            f["params"]["update"]["content"]["text"]
            for f in slash_frames
            if f.get("method") == "session/update"
            and f["params"]["update"]["sessionUpdate"] == "agent_message_chunk"
        ]
        joined = "\n".join(text_blobs)
        self.assertIn("Glass Box Route Inspection", joined)
        self.assertIn("Glass Box Trust Receipt", joined)

    def test_live_stdio_subprocesses_module_cli_and_studio_flag(self) -> None:
        rpc_input = (
            json.dumps({"jsonrpc": "2.0", "id": 0, "method": "initialize", "params": {"protocolVersion": 1}})
            + "\n"
            + json.dumps({"jsonrpc": "2.0", "id": 1, "method": "session/new", "params": {}})
            + "\n"
        )
        # 1. Direct module invocation
        proc_mod = subprocess.run(
            [sys.executable, "-B", "-m", "src.memoryos.acp_stdio"],
            cwd=str(REPO_ROOT),
            input=rpc_input,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc_mod.returncode, 0, proc_mod.stderr)
        mod_lines = [json.loads(x) for x in proc_mod.stdout.splitlines() if x.strip()]
        self.assertEqual(mod_lines[0]["result"]["agentInfo"]["name"], "jupiter-frank")
        self.assertTrue(mod_lines[1]["result"]["sessionId"].startswith("sess_"))

        # 2. JupiterStudio --acp flag (matches binary distribution in agent.json)
        proc_studio = subprocess.run(
            [sys.executable, "-B", "apps/jupiter_studio.py", "--acp"],
            cwd=str(REPO_ROOT),
            input=rpc_input,
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc_studio.returncode, 0, proc_studio.stderr)
        studio_lines = [json.loads(x) for x in proc_studio.stdout.splitlines() if x.strip()]
        self.assertEqual(studio_lines[0]["result"]["protocolVersion"], 1)

        # 3. memoryos acp --validate-manifest (matches uvx distribution in agent.json)
        proc_cli = subprocess.run(
            [sys.executable, "-B", "src/memoryos/cli.py", "acp", "--validate-manifest"],
            cwd=str(REPO_ROOT),
            capture_output=True,
            text=True,
            timeout=15,
        )
        self.assertEqual(proc_cli.returncode, 0, proc_cli.stderr)
        cli_doc = json.loads(proc_cli.stdout)
        self.assertTrue(cli_doc["valid"])


if __name__ == "__main__":
    unittest.main()
