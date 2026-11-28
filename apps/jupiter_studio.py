#!/usr/bin/env python3
"""
Jupiter Studio // MemoryOS Hybrid Desktop Workstation (Zero-Dependency Python stdlib server).

Features:
  1) Real-time SSE token streaming (/api/chat/stream) with reasoning display, Stop button and Dual Arena.
  2) Auto-Route (d3 + SpeculativeOffloadNet) across cloud providers -- AMD Token Lab, OpenAI, Google Gemini API,
     Groq, OpenRouter, Cerebras, NVIDIA NIM / Brev, DigitalOcean MI300X, Hugging Face Router -- and local
     servers -- AMD Lemonade Server (Ryzen AI), Ollama, vLLM and NVIDIA Flare.
  3) Frank-v1: built-in CPU continual-learning intent router (EWC + A-GEM, /api/frank/*).
  4) Memory Keeper: persistent SQLite Memory Vault of pinned facts (/api/memory/*).
  5) NEON control plane: circuit breakers, SHA-256 hash-chained ops ledger, recovery engine and
     declarative (zero-exec) plugin packs.
  6) Workspace scanner / context packer (root-contained, symlink-safe; see workspace_pack.py).

Network security model:
  * Binds to 127.0.0.1 by default. Non-loopback binds are refused unless --unsafe-lan is passed,
    and LAN mode always requires a random per-launch access token.
  * Loopback mode enforces Host / Origin / Referer / Sec-Fetch-Site checks (DNS-rebinding + CSRF),
    but has no token by default: any process running as your user can call the API. Pass
    --require-token (or JUPITER_STUDIO_REQUIRE_TOKEN=1) to require a token on loopback as well.
"""

from __future__ import annotations

import argparse
import base64
import hmac
import http.cookies
import ipaddress
import json
import math
import secrets
import os
import re
import shutil
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
import webbrowser
from collections import deque
from contextlib import closing
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

IS_FROZEN = bool(getattr(sys, "frozen", False))
BUNDLE_ROOT = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parents[1]))
APP_DIR = Path(sys.executable).resolve().parent if IS_FROZEN else Path(__file__).resolve().parents[1]
REPO_ROOT = APP_DIR

for _p in (str(BUNDLE_ROOT), str(APP_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)


def _parse_env_line(raw: str) -> Optional[Tuple[str, str]]:
    """Parse a single .env assignment supporting optional `export `, matching quotes, and unquoted comments."""
    line = raw.strip()
    if not line or line.startswith("#") or "=" not in line:
        return None
    if line.startswith("export "):
        line = line[7:].strip()
        if "=" not in line:
            return None
    k, v = line.split("=", 1)
    k = k.strip()
    v = v.strip()
    if not k:
        return None
    if len(v) >= 2 and v[0] == v[-1] and v[0] in ('"', "'"):
        v = v[1:-1]
    elif " #" in v:
        v = v.split(" #", 1)[0].rstrip()
    return k, v


def _bootstrap_standalone_env() -> None:
    """Ensure .env exists beside the executable on first launch and load it into os.environ."""
    env_file = APP_DIR / ".env"
    if IS_FROZEN and not env_file.exists():
        bundled_example = BUNDLE_ROOT / ".env.example"
        if bundled_example.exists():
            try:
                shutil.copy2(bundled_example, env_file)
            except Exception:
                pass
    if env_file.exists():
        try:
            for raw in env_file.read_text(encoding="utf-8-sig", errors="replace").splitlines():
                parsed = _parse_env_line(raw)
                if not parsed:
                    continue
                k, v = parsed
                if k not in os.environ:
                    os.environ[k] = v
        except Exception:
            pass


_bootstrap_standalone_env()

from src.memoryos.gpu_backends import MultiGPUDetector
from src.memoryos.router import (
    CEREBRAS_MODEL_MAP,
    DO_MODEL_MAP,
    GEMINI_MODEL_MAP,
    GROQ_MODEL_MAP,
    MISTRAL_MODEL_MAP,
    MODEL_PROFILES,
    NVIDIA_MODEL_MAP,
    OPENROUTER_MODEL_MAP,
    _get_cerebras_credentials,
    _get_do_credentials,
    _get_gemini_credentials,
    _get_groq_credentials,
    _get_mistral_credentials,
    _get_nvidia_credentials,
    _get_openai_credentials,
    _get_openrouter_credentials,
    _get_tokenlab_credentials,
    _is_configured_key,
    _local_d3_fallback,
    get_cloud_provider_status,
    get_policy_telemetry,
    route_task,
    select_model_with_d3,
)
from src.memoryos.workspace_pack import (
    export_copilot_bundle,
    get_git_branch,
    pack_workspace_context,
    scan_workspace_files,
)


def _safe_int_env(name: str, default: int, min_val: int = 1, max_val: int = 65535) -> int:
    try:
        val = int(os.getenv(name, str(default)))
        if min_val <= val <= max_val:
            return val
    except (TypeError, ValueError):
        pass
    return default


PORT = _safe_int_env("JUPITER_STUDIO_PORT", 7860)
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434")
MAX_REQUEST_BODY_BYTES = 16 * 1024 * 1024  # 16 MB request cap
MAX_IMAGE_DATA_CHARS = 12 * 1024 * 1024  # 12 MB data-URI cap
MAX_HISTORY_ITEMS = 20
_LOCAL_ORIGIN_HOSTS = {"127.0.0.1", "localhost", "::1"}
_SESSION_ID_RE = re.compile(r"^[A-Za-z0-9_-]{1,64}$")
_SAFE_IMAGE_DATA_URI_RE = re.compile(
    r"^data:image/(?:png|jpe?g|gif|webp|bmp|avif);base64,[A-Za-z0-9+/=\s]+$",
    re.IGNORECASE,
)
_STRICT_HOST_RE = re.compile(
    r"^(?:\[[0-9a-fA-F:]+\]|[A-Za-z0-9.-]+)(?::\d{1,5})?$"
)
_TOKEN_COOKIE_NAME = "jupiter_studio_token"
_ACCESS_TOKEN_RE = re.compile(r"^[A-Za-z0-9_-]{16,128}$")


def _is_loopback_bind_host(host: str) -> bool:
    """True only for loopback addresses. An empty host means 'all interfaces' and is NOT loopback."""
    cleaned = (host or "").strip().lower().strip("[]")
    if cleaned == "localhost":
        return True
    try:
        return ipaddress.ip_address(cleaned).is_loopback
    except ValueError:
        return False


def _bind_host_error(host: str, unsafe_lan: bool) -> Optional[str]:
    """Return an error message if binding to `host` is not allowed, else None."""
    if _is_loopback_bind_host(host) or unsafe_lan:
        return None
    shown = host if host else "'' (all interfaces)"
    return (
        f"Refusing to bind Jupiter Studio to {shown}: this exposes your API keys and workspace to the "
        "network. Use the default 127.0.0.1, or pass --unsafe-lan (a per-launch access token will be required)."
    )


def _is_allowed_origin(origin: str) -> bool:
    """Allow CORS only from local loopback origins to prevent cross-site exfiltration."""
    if not origin:
        return True
    cleaned = origin.strip()
    if any(ch.isspace() for ch in cleaned):
        return False
    try:
        parsed = urllib.parse.urlsplit(cleaned)
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https"):
        return False
    if parsed.username is not None or parsed.password is not None:
        return False
    if parsed.path not in ("", "/") or parsed.query or parsed.fragment:
        return False
    return (parsed.hostname or "").lower() in _LOCAL_ORIGIN_HOSTS


def _is_private_or_local_host(hostname: str) -> bool:
    """Block loopback, private, link-local, multicast, and internal hostnames in remote image URLs."""
    host = (hostname or "").strip().lower().rstrip(".")
    if not host or host in _LOCAL_ORIGIN_HOSTS or host.endswith((".local", ".internal", ".localhost")):
        return True
    try:
        ip = ipaddress.ip_address(host)
        return (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        )
    except ValueError:
        return False


def _safe_nonneg_int(val: Any, default: int = 0) -> int:
    if isinstance(val, bool):
        return default
    try:
        return max(0, int(val or 0))
    except (TypeError, ValueError):
        return default


def _make_markdown_fence(content: str) -> str:
    longest = 2
    run = 0
    for ch in content:
        if ch == "`":
            run += 1
            if run > longest:
                longest = run
        else:
            run = 0
    return "`" * (longest + 1)


def _sanitize_image_url(image_base64: Any) -> Optional[str]:
    """Allow only bounded raster data:image/*;base64,... URIs or public https:// image URLs."""
    if not isinstance(image_base64, str):
        return None
    cleaned = image_base64.strip()
    if not cleaned:
        return None
    if len(cleaned) > MAX_IMAGE_DATA_CHARS:
        raise ValueError("Attached image exceeds 12 MB limit")
    if _SAFE_IMAGE_DATA_URI_RE.match(cleaned):
        return cleaned
    lower = cleaned.lower()
    if lower.startswith("https://"):
        try:
            parsed = urllib.parse.urlsplit(cleaned)
        except ValueError as exc:
            raise ValueError("Unsupported image format: malformed https:// URL") from exc
        if parsed.username is not None or parsed.password is not None:
            raise ValueError("Unsupported image format: credentials in image URL are not allowed")
        if parsed.netloc and parsed.hostname and not _is_private_or_local_host(parsed.hostname):
            return cleaned
        raise ValueError("Unsupported image format: private or loopback image URLs are not allowed")
    raise ValueError("Unsupported image format: expected raster data:image/...;base64,... or public https:// URL")


def _extract_raw_base64_image(image_data_uri: Optional[str]) -> Optional[str]:
    """Extract raw base64 payload from a validated raster data:image/*;base64,... URI."""
    if not image_data_uri or not _SAFE_IMAGE_DATA_URI_RE.match(image_data_uri):
        return None
    _, b64_part = image_data_uri.split(";base64,", 1)
    cleaned = re.sub(r"\s+", "", b64_part)
    return cleaned or None


def _sanitize_history(history: Any) -> List[Dict[str, str]]:
    """Whitelist user/assistant turns and cap history length (blocks system-role injection)."""
    if not isinstance(history, list):
        return []
    out: List[Dict[str, str]] = []
    for item in history[-MAX_HISTORY_ITEMS:]:
        if not isinstance(item, dict):
            continue
        role = str(item.get("role") or "user").strip().lower()
        if role not in ("user", "assistant"):
            continue
        content = item.get("content")
        if not isinstance(content, str):
            continue
        if content:
            out.append({"role": role, "content": content})
    return out


def _get_local_vllm_credentials() -> Tuple[str, str]:
    """Return (api_key, base_url) for a local vLLM / SGLang / TensorFold OpenAI-compatible server."""
    base_url = os.getenv("LOCAL_VLLM_BASE_URL", "http://127.0.0.1:8000/v1").strip().rstrip("/")
    api_key = os.getenv("LOCAL_VLLM_API_KEY", "EMPTY").strip()
    return api_key, base_url


def _get_nvidia_flare_credentials() -> Tuple[str, str]:
    """Return (api_key, base_url) for a local NVIDIA Flare (DGX Spark Rust inference server) endpoint."""
    base_url = os.getenv("NVIDIA_FLARE_BASE_URL", "http://127.0.0.1:8080/v1").strip().rstrip("/")
    api_key = os.getenv("NVIDIA_FLARE_API_KEY", "EMPTY").strip()
    return api_key, base_url


_LEMONADE_CACHE: Dict[str, Any] = {"url": None, "checked": 0.0, "alive": False}
_LEMONADE_CACHE_LOCK = threading.Lock()


def _is_private_or_wsl_ip(addr: str) -> bool:
    try:
        ip_obj = ipaddress.ip_address(addr.strip("[]"))
        return ip_obj.is_private and not ip_obj.is_loopback
    except ValueError:
        return False


def _discover_wsl_host_ips() -> List[str]:
    """Return likely Windows host IPs when running inside WSL2 (filtering out public DNS servers like 8.8.8.8)."""
    ips: List[str] = []
    # Prefer default route gateway (Windows vEthernet adapter inside WSL2 NAT)
    try:
        import subprocess
        out = subprocess.check_output(["ip", "route"], text=True, timeout=0.6)
        for line in out.splitlines():
            parts = line.split()
            if len(parts) >= 3 and parts[0] == "default" and parts[1] == "via":
                gw = parts[2].strip()
                if _is_private_or_wsl_ip(gw):
                    ips.append(gw)
    except Exception:
        pass
    try:
        for line in Path("/etc/resolv.conf").read_text(encoding="utf-8", errors="replace").splitlines():
            if line.startswith("nameserver"):
                parts = line.split()
                if len(parts) >= 2:
                    addr = parts[1].strip()
                    if _is_private_or_wsl_ip(addr):
                        ips.append(addr)
    except Exception:
        pass
    return list(dict.fromkeys(ips))


def _normalize_lemonade_base(raw_url: str) -> str:
    clean = str(raw_url or "").strip().rstrip("/")
    if not clean:
        return "http://127.0.0.1:13305/api/v1"
    parsed = urllib.parse.urlparse(clean)
    if parsed.path in ("", "/"):
        return f"{clean}/api/v1"
    return clean


def _extract_lemonade_models(payload: Optional[Dict[str, Any]]) -> List[str]:
    if not isinstance(payload, dict):
        return []
    found: List[str] = []
    # OpenAI /api/v1/models schema: {"data": [{"id": "...", "model_name": "..."}]}
    for item in payload.get("data", []) if isinstance(payload.get("data"), list) else []:
        if isinstance(item, dict):
            mid = str(item.get("id") or item.get("model_name") or item.get("checkpoint") or "").strip()
            if mid and mid not in found:
                found.append(mid)
    # Native Lemonade /api/v1/health schema: {"status": "ok", "model_loaded": "...", "all_models_loaded": [{"model_name": "..."}]}
    loaded_top = str(payload.get("model_loaded") or "").strip()
    if loaded_top and loaded_top not in found:
        found.append(loaded_top)
    for item in payload.get("all_models_loaded", []) if isinstance(payload.get("all_models_loaded"), list) else []:
        if isinstance(item, dict):
            mname = str(item.get("model_name") or item.get("id") or "").strip()
            if mname and mname not in found:
                found.append(mname)
    return found


def _probe_lemonade_endpoint(base_url: str, timeout: float = 0.8) -> Tuple[bool, List[str]]:
    """Probe Lemonade via /models and native /health (handles schema & path variations cleanly)."""
    norm = _normalize_lemonade_base(base_url)
    root = norm[:-7] if norm.endswith("/api/v1") else (norm[:-3] if norm.endswith("/v1") else norm)
    models: List[str] = []
    alive = False

    for url in dict.fromkeys([f"{norm}/models", f"{norm}/health", f"{root}/api/v1/health"]):
        resp = _http_ok(url, timeout)
        if isinstance(resp, dict):
            if "data" in resp or resp.get("status") == "ok" or "all_models_loaded" in resp or "model_loaded" in resp:
                alive = True
                for mid in _extract_lemonade_models(resp):
                    if mid not in models:
                        models.append(mid)
                if models:
                    break
    return alive, models


def _get_lemonade_credentials() -> Tuple[str, str]:
    """Return (api_key, base_url) for a local AMD Lemonade Server (Ryzen AI XDNA 2 / FastFlowLM) endpoint."""
    env_url = os.getenv("LEMONADE_BASE_URL", "").strip()
    api_key = os.getenv("LEMONADE_API_KEY", "EMPTY").strip()
    if env_url:
        return api_key, _normalize_lemonade_base(env_url)

    now = time.time()
    with _LEMONADE_CACHE_LOCK:
        ttl = 10.0 if _LEMONADE_CACHE.get("alive") else 2.0
        if _LEMONADE_CACHE["checked"] and now - _LEMONADE_CACHE["checked"] < ttl and _LEMONADE_CACHE["url"]:
            return api_key, _LEMONADE_CACHE["url"]

    candidates = ["http://127.0.0.1:13305/api/v1"]
    for addr in _discover_wsl_host_ips():
        fmt = f"[{addr}]" if ":" in addr and not addr.startswith("[") else addr
        candidates.append(f"http://{fmt}:13305/api/v1")

    found = candidates[0]
    is_alive = False
    for cand in dict.fromkeys(candidates):
        ok, _ = _probe_lemonade_endpoint(cand, 0.6)
        if ok:
            found = cand
            is_alive = True
            break

    with _LEMONADE_CACHE_LOCK:
        _LEMONADE_CACHE.update(url=found, checked=time.time(), alive=is_alive)
    return api_key, found


def _get_huggingface_credentials() -> Tuple[str, str]:
    """Return (api_key, base_url) for Hugging Face Inference Providers (zero-download serverless router)."""
    base_url = os.getenv("HF_BASE_URL", "https://router.huggingface.co/v1").strip().rstrip("/")
    api_key = (os.getenv("HF_TOKEN") or os.getenv("HUGGINGFACE_API_KEY") or "").strip()
    return api_key, base_url

try:
    from apps.jupiter_studio_ui import STUDIO_HTML as HTML_PAGE
except ImportError:
    from jupiter_studio_ui import STUDIO_HTML as HTML_PAGE

_OLLAMA_CACHE: Dict[str, Any] = {"host": None, "checked": 0.0}
_OLLAMA_CACHE_LOCK = threading.Lock()


def _http_ok(url: str, timeout: float = 1.2) -> Optional[Dict[str, Any]]:
    try:
        with urllib.request.urlopen(url, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace") or "{}")
    except Exception:
        return None


def _resolve_ollama_host() -> Optional[str]:
    """Find a live Ollama server: OLLAMA_HOST, localhost, or the Windows host when running under WSL."""
    now = time.time()
    with _OLLAMA_CACHE_LOCK:
        if now - _OLLAMA_CACHE["checked"] < 10 and _OLLAMA_CACHE["checked"]:
            return _OLLAMA_CACHE["host"]
    candidates = [os.getenv("OLLAMA_HOST", OLLAMA_HOST).rstrip("/"), "http://127.0.0.1:11434"]
    for addr in _discover_wsl_host_ips():
        fmt = f"[{addr}]" if ":" in addr and not addr.startswith("[") else addr
        candidates.append(f"http://{fmt}:11434")
    found = None
    for cand in dict.fromkeys(candidates):
        if _http_ok(f"{cand}/api/tags") is not None:
            found = cand
            break
    with _OLLAMA_CACHE_LOCK:
        _OLLAMA_CACHE.update(host=found, checked=time.time())
    return found


_PROVIDER_RUNTIME_ERRORS: Dict[str, str] = {}
_PROVIDER_ERR_LOCK = threading.Lock()
_PROVIDER_TO_SHORT: Dict[str, str] = {
    "AMD Token Lab": "cloud",
    "OpenAI Cloud": "openai",
    "Google Gemini API": "gemini",
    "Groq Cloud": "groq",
    "Mistral Cloud": "mistral",
    "OpenRouter": "openrouter",
    "Cerebras Cloud": "cerebras",
    "NVIDIA NIM": "nv",
    "DigitalOcean MI300X": "do",
    "Hugging Face Router": "hf",
}


def _is_quota_or_billing_detail(code: int, detail: str) -> bool:
    if code in (401, 402, 403):
        return True
    if code == 429:
        low = detail.lower()
        return any(tok in low for tok in ("insufficient_quota", "no credits", "add credits", "pre-paid", "billing", "current quota"))
    return False


def _record_provider_runtime_error(
    provider_key: str,
    code: int,
    detail: str,
    retry_after: Optional[str] = None,
) -> Optional[str]:
    short = _PROVIDER_TO_SHORT.get(provider_key)
    is_billing = _is_quota_or_billing_detail(code, detail)
    if short and int(code) == 429 and not is_billing:
        try:
            _get_cooldown_ring().record_rate_limit(short, int(code), retry_after_header=retry_after, reason=detail)
        except Exception:
            pass
    if not short or not is_billing:
        return None
    if code == 402 or "pre-paid" in detail.lower() or "credits" in detail.lower() or "insufficient_quota" in detail.lower():
        msg = f"{provider_key}: no API credits remaining (HTTP {code})"
    else:
        msg = f"{provider_key}: API key rejected (HTTP {code})"
    with _PROVIDER_ERR_LOCK:
        _PROVIDER_RUNTIME_ERRORS[short] = msg
    return msg


def _clear_provider_runtime_error(provider_key: str) -> None:
    short = _PROVIDER_TO_SHORT.get(provider_key)
    if not short:
        return
    with _PROVIDER_ERR_LOCK:
        _PROVIDER_RUNTIME_ERRORS.pop(short, None)
    try:
        _get_cooldown_ring().clear(short)
    except Exception:
        pass


def _get_provider_runtime_error(short: str) -> str:
    with _PROVIDER_ERR_LOCK:
        return _PROVIDER_RUNTIME_ERRORS.get(short, "")


def _is_provider_usable(short: str) -> bool:
    with _PROVIDER_ERR_LOCK:
        return short not in _PROVIDER_RUNTIME_ERRORS


def _count_local_ollama_manifests() -> int:
    try:
        lib = Path.home() / ".ollama" / "models" / "manifests" / "registry.ollama.ai" / "library"
        if lib.is_dir():
            return sum(1 for p in lib.rglob("*") if p.is_file())
    except Exception:
        pass
    return 0


def _probe_configured_cloud_credits(timeout: float = 5.0) -> None:
    """Test configured cloud providers with a minimal 1-token check to catch 0-credit/401 keys early."""
    status = get_cloud_provider_status()
    targets: List[Tuple[str, str, str, str]] = []
    if status["amd_tokenlab"]["configured"]:
        k, u = _get_tokenlab_credentials()
        targets.append(("AMD Token Lab", "Gemma-4-31B-IT", k, u))
    if status.get("openai", {}).get("configured"):
        k, u = _get_openai_credentials()
        targets.append(("OpenAI Cloud", "gpt-4o-mini", k, u))
    if status.get("huggingface", {}).get("configured"):
        k, u = _get_huggingface_credentials()
        targets.append(("Hugging Face Router", "Qwen/Qwen2.5-72B-Instruct", k, u))
    if status.get("groq", {}).get("configured"):
        k, u = _get_groq_credentials()
        targets.append(("Groq Cloud", GROQ_MODEL_MAP["MiniCPM5-2B"], k, u))
    if status.get("mistral", {}).get("configured"):
        k, u = _get_mistral_credentials()
        targets.append(("Mistral Cloud", MISTRAL_MODEL_MAP["MiniCPM5-2B"], k, u))
    if status.get("openrouter", {}).get("configured"):
        k, u = _get_openrouter_credentials()
        targets.append(("OpenRouter", OPENROUTER_MODEL_MAP["MiniCPM5-2B"], k, u))
    if status.get("cerebras", {}).get("configured"):
        k, u = _get_cerebras_credentials()
        targets.append(("Cerebras Cloud", CEREBRAS_MODEL_MAP["MiniCPM5-2B"], k, u))
    if status["nvidia_brev"]["configured"]:
        k, u = _get_nvidia_credentials()
        targets.append(("NVIDIA NIM", NVIDIA_MODEL_MAP["MiniCPM5-2B"], k, u))
    if status["digitalocean_mi300x"]["configured"]:
        k, u = _get_do_credentials()
        targets.append(("DigitalOcean MI300X", DO_MODEL_MAP["MiniCPM5-2B"], k, u))

    def _check_one(prov_key: str, model_id: str, api_key: str, base_url: str) -> None:
        url = f"{base_url.rstrip('/')}/chat/completions"
        body = json.dumps({
            "model": model_id,
            "messages": [{"role": "user", "content": "OK"}],
            "max_tokens": 4,
            "temperature": 0,
        }).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=body,
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {api_key}",
                "User-Agent": "MemoryOS-Probe/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout):
                _clear_provider_runtime_error(prov_key)
        except urllib.error.HTTPError as http_err:
            detail = ""
            try:
                detail = http_err.read().decode("utf-8", errors="replace")[:350]
            except Exception:
                pass
            finally:
                try:
                    http_err.close()
                except Exception:
                    pass
            _record_provider_runtime_error(prov_key, http_err.code, detail)
        except Exception:
            pass

    if not targets:
        return
    threads = [threading.Thread(target=_check_one, args=t, daemon=True) for t in targets]
    for th in threads:
        th.start()
    for th in threads:
        th.join(timeout=timeout + 1.0)


def _probe_model_availability(force_refresh: bool = False) -> Dict[str, Any]:
    """Report which execution providers can actually serve a request right now."""
    if force_refresh:
        with _OLLAMA_CACHE_LOCK:
            _OLLAMA_CACHE.update(host=None, checked=0.0)
        with _LEMONADE_CACHE_LOCK:
            _LEMONADE_CACHE.update(checked=0.0, alive=False)
        _probe_configured_cloud_credits(timeout=4.5)

    cloud = get_cloud_provider_status()
    host = _resolve_ollama_host()
    installed: List[str] = []
    if host:
        tags = _http_ok(f"{host}/api/tags") or {}
        installed = [m.get("name", "") for m in tags.get("models", []) if isinstance(m, dict)]
    _, vllm_url = _get_local_vllm_credentials()
    _, flare_url = _get_nvidia_flare_credentials()
    _, lemonade_url = _get_lemonade_credentials()
    lemonade_ok, lemonade_installed = _probe_lemonade_endpoint(lemonade_url, 0.8)
    hf_ready = bool(cloud.get("huggingface", {}).get("configured"))
    groq_ready = bool(cloud.get("groq", {}).get("configured"))
    mistral_ready = bool(cloud.get("mistral", {}).get("configured"))
    openrouter_ready = bool(cloud.get("openrouter", {}).get("configured"))
    cerebras_ready = bool(cloud.get("cerebras", {}).get("configured"))
    openai_ready = bool(cloud.get("openai", {}).get("configured"))
    gemini_ready = bool(cloud.get("gemini", {}).get("configured"))

    lemonade_ready = bool(lemonade_ok and len(lemonade_installed) > 0)
    lemonade_reason = ""
    if lemonade_ok and not lemonade_installed:
        lemonade_reason = (
            f"Lemonade Server running at {lemonade_url}, but 0 models downloaded "
            "(run `lemonade-server pull Qwen3-4B-Instruct-2507-GGUF`)"
        )
    elif not lemonade_ok:
        is_wsl = False
        try:
            is_wsl = "microsoft" in Path("/proc/version").read_text(encoding="utf-8", errors="replace").lower()
        except Exception:
            pass
        if is_wsl:
            lemonade_reason = (
                f"No TCP response at {lemonade_url} (WSL2 NAT cannot reach Windows 127.0.0.1:13305 unless "
                "networkingMode=mirrored, --host 0.0.0.0, or running Studio natively on Windows)"
            )
        else:
            lemonade_reason = f"No Lemonade Server at {lemonade_url}"

    ollama_reason = "Ollama not running - start the Ollama app"
    if not host:
        local_manifests = _count_local_ollama_manifests()
        if local_manifests > 0:
            ollama_reason = f"Ollama stopped ({local_manifests} local model(s) on disk) - start Ollama app"

    def state(ok: bool, reason: str) -> Dict[str, Any]:
        return {"ready": ok, "reason": "" if ok else reason}

    def cloud_state(short_key: str, configured: bool, unconfigured_reason: str) -> Dict[str, Any]:
        if not configured:
            return {"ready": False, "reason": unconfigured_reason, "billing_error": False}
        rt_err = _get_provider_runtime_error(short_key)
        if rt_err:
            return {"ready": False, "reason": rt_err, "billing_error": True}
        return {"ready": True, "reason": "", "billing_error": False}

    vllm_resp = _http_ok(f"{vllm_url}/models", 0.8)
    vllm_installed: List[str] = []
    if isinstance(vllm_resp, dict):
        for item in vllm_resp.get("data") or []:
            if isinstance(item, dict) and item.get("id"):
                mid = str(item["id"]).strip()
                if mid and mid not in vllm_installed:
                    vllm_installed.append(mid)

    return {
        "providers": {
            "studio": state(True, ""),
            "cloud": cloud_state("cloud", cloud["amd_tokenlab"]["configured"], "Set TOKENLAB_API_KEY in .env"),
            "openai": cloud_state("openai", openai_ready, "Set OPENAI_API_KEY in .env"),
            "gemini": cloud_state("gemini", gemini_ready, "Set GEMINI_API_KEY in .env"),
            "groq": cloud_state("groq", groq_ready, "Set GROQ_API_KEY in .env"),
            "mistral": cloud_state("mistral", mistral_ready, "Set MISTRAL_API_KEY in .env"),
            "openrouter": cloud_state("openrouter", openrouter_ready, "Set OPENROUTER_API_KEY in .env"),
            "cerebras": cloud_state("cerebras", cerebras_ready, "Set CEREBRAS_API_KEY in .env"),
            "nv": cloud_state("nv", cloud["nvidia_brev"]["configured"], "Set NVIDIA_API_KEY in .env"),
            "do": cloud_state("do", cloud["digitalocean_mi300x"]["configured"], "Set DO_MODEL_ACCESS_KEY in .env"),
            "hf": cloud_state("hf", hf_ready, "Set HF_TOKEN in .env"),
            "lemonade": state(lemonade_ready, lemonade_reason),
            "vllm": state(vllm_resp is not None, f"No vLLM server at {vllm_url}"),
            "flare": state(_http_ok(f"{flare_url}/models", 0.8) is not None, f"No Flare server at {flare_url}"),
            "ollama": state(bool(host), ollama_reason),
            "auto": state(True, ""),
        },
        "ollama_host": host,
        "ollama_installed": installed,
        "lemonade_url": lemonade_url,
        "lemonade_installed": lemonade_installed,
        "vllm_url": vllm_url,
        "vllm_installed": vllm_installed,
    }


_SPEC_MODEL: Any = None
_SPEC_MODEL_LOCK = threading.Lock()
_TELEM_LOCK = threading.Lock()
_LAST_OFFLOAD_TS: Optional[float] = None
_LAST_TARGET_SEEN: str = "auto:d3"
_MODEL_SWITCH_COUNT: int = 0
_STUDIO_START_TS: float = time.time()

_STUDIO_SYSTEM_PROMPT = (
    "You are an AI systems engineer and coding assistant inside MemoryOS // Jupiter Studio. "
    "Architecture facts (never invent unimplemented subsystems like NVMe SSD weight streaming): "
    "MemoryOS uses a local host CPU delta gate + SpeculativeOffloadNet MLP (4->8->1) and d3 router "
    "to route prompts across cloud GPUs (AMD Token Lab, OpenAI Cloud, Google Gemini API, NVIDIA NIM, DigitalOcean MI300X, HF Router) "
    "or local servers (AMD Lemonade Server / FastFlowLM on Ryzen AI XDNA 2, Ollama, vLLM/Flare), "
    "keeping local GPU VRAM at 0 MB when offloaded. "
    "Frank-v1 is Jupiter Studio's built-in CPU continual-learning neural router (not a human student). "
    "Never claim you wrote a fact into QuietAdvisorDB.sqlite unless the user explicitly pinned it through the app."
)


def _record_target_activity(target_key: str, did_offload: bool = False) -> None:
    """Update real runtime offload timestamp and target-switch counter."""
    global _LAST_OFFLOAD_TS, _LAST_TARGET_SEEN, _MODEL_SWITCH_COUNT
    with _TELEM_LOCK:
        if did_offload:
            _LAST_OFFLOAD_TS = time.time()
        if target_key and target_key != _LAST_TARGET_SEEN:
            _MODEL_SWITCH_COUNT += 1
            _LAST_TARGET_SEEN = target_key


def _local_route_preview(prompt: str, has_image: bool, total_chars: int) -> Tuple[str, str]:
    """Zero-network local d3 preview used during typing/speculation (never hits remote /v1/systemone)."""
    state_text = (
        f"Prompt preview ({total_chars} chars, has image input: {str(has_image).lower()}): {prompt[:240]}"
    )
    criteria = {
        "vision_heavy": "Requires vision",
        "balanced_code": "Requires code or architecture",
        "fast_light": "Short simple query",
    }
    decision = _local_d3_fallback(state_text=state_text, criteria=criteria, model="d3-local")
    tier = str(decision.get("choice") or ("vision_heavy" if has_image else "balanced_code"))
    if tier == "fast_light":
        # Interactive Studio routes short chat to 27B/31B unless local selected explicitly
        tier = "balanced_code"
    model_map = {
        "vision_heavy": "Gemma-4-31B-IT",
        "balanced_code": "Qwen3.8-27B",
        "fast_light": "Qwen3.8-27B",
    }
    return model_map.get(tier, "Qwen3.8-27B"), tier


def _is_local_execution_provider(provider_key: str, is_local_ollama: bool) -> bool:
    """Return True when inference executes on a local host/LAN server rather than external cloud."""
    if is_local_ollama:
        return True
    low = (provider_key or "").lower()
    return any(tok in low for tok in ("lemonade", "ollama", "local vllm", "nvidia flare", "frank", "built-in"))


_FRANK_MODEL: Any = None
_FRANK_MODEL_LOCK = threading.Lock()
_LAST_FRANK_PREDICTION: Optional[Dict[str, Any]] = None


def _get_frank_model():
    global _FRANK_MODEL
    if _FRANK_MODEL is None:
        with _FRANK_MODEL_LOCK:
            if _FRANK_MODEL is None:
                try:
                    from src.memoryos.frank import FrankModel
                except ImportError:
                    from memoryos.frank import FrankModel
                try:
                    _FRANK_MODEL = FrankModel.load()
                except Exception:
                    from src.memoryos.frank import TRAINING_CURRICULUM
                    m = FrankModel.create_fresh()
                    m.fit_continual(TRAINING_CURRICULUM, epochs=130, lr=0.45, ewc_lambda=0.0)
                    _FRANK_MODEL = m
    return _FRANK_MODEL


def _predict_frank_intent(prompt: str, record: bool = False) -> Dict[str, Any]:
    global _LAST_FRANK_PREDICTION
    fm = _get_frank_model()
    ewc_protected = bool(fm._ewc_fisher is not None)
    query = str(prompt or "").strip()
    if not query:
        return {
            "model": fm.model_name,
            "version": fm.version,
            "intent": "idle",
            "confidence": 0.0,
            "confidence_pct": 0.0,
            "latency_us": 0.0,
            "probs": {},
            "ewc_protected": ewc_protected,
        }
    pred = fm.predict(query)
    out = {
        "model": pred["model"],
        "version": pred["version"],
        "intent": pred["intent"],
        "confidence": pred["confidence"],
        "confidence_pct": round(float(pred["confidence"]) * 100.0, 1),
        "latency_us": pred["latency_us"],
        "probs": pred["probs"],
        "ewc_protected": ewc_protected,
    }
    if record:
        with _FRANK_MODEL_LOCK:
            _LAST_FRANK_PREDICTION = {**out, "prompt_preview": query[:120]}
    return out


def _run_frank_turn(raw_prompt: str) -> Dict[str, Any]:
    try:
        from src.memoryos.frank import run_frank_assistant_turn
    except ImportError:
        from memoryos.frank import run_frank_assistant_turn
    prof = MultiGPUDetector.get_active_profile()
    vault = _get_memory_vault()
    return run_frank_assistant_turn(
        prompt=raw_prompt,
        gpu_profile=prof.__dict__,
        vault_summary=vault.get_summary(),
        recalled_facts=vault.recall(raw_prompt, limit=3) if raw_prompt.strip() else [],
        frank_model=_get_frank_model(),
    )


def _run_live_speculation(body: Dict[str, Any]) -> Dict[str, Any]:
    """Run the real 4->8->1 SpeculativeOffloadModel MLP + local d3 preview (zero network calls)."""
    global _SPEC_MODEL
    prompt = str(body.get("prompt") or "")
    target = str(body.get("target") or "auto:d3").strip()
    has_image = bool(body.get("has_image"))
    file_count = _safe_nonneg_int(body.get("file_count"), 0)
    extra_chars = _safe_nonneg_int(body.get("extra_chars"), 0)
    total_chars = len(prompt) + extra_chars
    est_tokens = max(1, total_chars // 4)

    with _TELEM_LOCK:
        secs_since = (time.time() - _LAST_OFFLOAD_TS) if _LAST_OFFLOAD_TS else 60.0
        uptime_mins = max(1.0, (time.time() - _STUDIO_START_TS) / 60.0)
        switch_rate = min(1.0, _MODEL_SWITCH_COUNT / max(4.0, uptime_mins * 2.0))

    mlp_us = 0.0
    try:
        model = _SPEC_MODEL
        if model is None:
            with _SPEC_MODEL_LOCK:
                if _SPEC_MODEL is None:
                    _SPEC_MODEL = _get_memory_vault()._load_or_init_model()
                model = _SPEC_MODEL

        # Map prompt complexity, context load, and real session counters into normalized MLP features
        complexity = min(1.0, (len(prompt) / 600.0) + (0.35 if has_image else 0.0) + (0.15 * min(3, file_count)))
        ctx_util = min(1.0, max(0.05, est_tokens / 4096.0))
        features = {
            "mse_delta_norm": round(max(0.15, complexity), 4),
            "context_utilization": round(ctx_util, 4),
            "secs_since_offload": round(min(1.0, secs_since / 120.0), 4),
            "model_switch_rate": round(switch_rate, 4),
        }
        t0 = time.perf_counter_ns()
        p_offload = model.predict_proba(features)
        if p_offload >= model.tau_hi:
            action = "offload_now"
        elif p_offload <= model.tau_lo:
            action = "skip"
        else:
            action = "digest"
        mlp_us = round((time.perf_counter_ns() - t0) / 1000.0, 2)
    except Exception:
        p_offload = 0.88
        action = "offload_now"
        mlp_us = 0.0

    local_target = target.startswith(("ollama:", "lemonade:", "vllm:", "flare:", "studio:"))
    if target == "studio:frank":
        selected_model, selected_tier = "Frank-v1", "builtin_helper"
    elif target == "auto:d3":
        selected_model, selected_tier = _local_route_preview(prompt, has_image, total_chars)
    else:
        selected_model = target.split(":", 1)[1] if ":" in target else target
        selected_tier = "local_device" if local_target else "explicit_cloud"

    if local_target:
        vram_saved_gb = 0.0
    else:
        upper = selected_model.upper()
        if "72B" in upper or "70B" in upper:
            vram_saved_gb = 42.0
        elif "31B" in upper or "32B" in upper:
            vram_saved_gb = 18.5
        elif "27B" in upper:
            vram_saved_gb = 16.2
        elif "DEEPSEEK" in upper:
            vram_saved_gb = 14.0
        elif "2B" in upper:
            vram_saved_gb = 2.4
        else:
            vram_saved_gb = 8.0

    frank_pred = None
    try:
        frank_pred = _predict_frank_intent(prompt, record=False)
    except Exception:
        frank_pred = None

    return {
        "p_offload": round(float(p_offload), 4),
        "action": action,
        "mlp_latency_us": mlp_us,
        "predicted_model": selected_model,
        "predicted_tier": selected_tier,
        "est_tokens": est_tokens,
        "vram_saved_gb": vram_saved_gb,
        "is_local": local_target,
        "frank": frank_pred,
    }


def _get_studio_db_path() -> Path:
    return REPO_ROOT / "QuietAdvisorDB.sqlite"


def _get_memory_vault():
    try:
        from src.memoryos.memory_keeper import MemoryVault
    except ImportError:
        from memoryos.memory_keeper import MemoryVault
    return MemoryVault(db_path=_get_studio_db_path())


def _get_cloud_video():
    try:
        from src.memoryos import cloud_video
    except ImportError:
        from memoryos import cloud_video
    return cloud_video


def _get_hf_hub():
    try:
        from src.memoryos import hf_hub
    except ImportError:
        from memoryos import hf_hub
    return hf_hub


def _get_hardware_fabric():
    try:
        from src.memoryos import hardware_fabric
    except ImportError:
        from memoryos import hardware_fabric
    return hardware_fabric


_LOCAL_BRIDGE_INSTANCE: Any = None
_LOCAL_BRIDGE_LOCK = threading.Lock()


def _get_local_context_bridge():
    global _LOCAL_BRIDGE_INSTANCE
    try:
        from src.memoryos.local_context_bridge import LocalContextBridge
    except ImportError:
        from memoryos.local_context_bridge import LocalContextBridge
    with _LOCAL_BRIDGE_LOCK:
        if _LOCAL_BRIDGE_INSTANCE is None:
            _LOCAL_BRIDGE_INSTANCE = LocalContextBridge(
                manifest_path=REPO_ROOT / "workspace_manifest.json",
                db_path=_get_studio_db_path(),
            )
        return _LOCAL_BRIDGE_INSTANCE


_GW_CACHE_INSTANCE: Any = None
_GW_CACHE_DB_PATH: Optional[Path] = None
_GW_CACHE_LOCK = threading.Lock()
_COOLDOWN_RING: Any = None
_FAILOVER_LOG: Any = None


def _get_gateway_cache():
    global _GW_CACHE_INSTANCE, _GW_CACHE_DB_PATH
    try:
        from src.memoryos.gateway_cache import GatewayPromptCache
    except ImportError:
        from memoryos.gateway_cache import GatewayPromptCache
    cur_db = _get_studio_db_path()
    with _GW_CACHE_LOCK:
        if _GW_CACHE_INSTANCE is None or _GW_CACHE_DB_PATH != cur_db:
            _GW_CACHE_INSTANCE = GatewayPromptCache(db_path=cur_db)
            _GW_CACHE_DB_PATH = cur_db
        return _GW_CACHE_INSTANCE


def _get_cooldown_ring():
    global _COOLDOWN_RING
    if _COOLDOWN_RING is None:
        try:
            from src.memoryos.gateway_cache import ProviderCooldownRing
        except ImportError:
            from memoryos.gateway_cache import ProviderCooldownRing
        _COOLDOWN_RING = ProviderCooldownRing()
    return _COOLDOWN_RING


def _get_failover_log():
    global _FAILOVER_LOG
    if _FAILOVER_LOG is None:
        try:
            from src.memoryos.gateway_cache import FailoverAuditLog
        except ImportError:
            from memoryos.gateway_cache import FailoverAuditLog
        _FAILOVER_LOG = FailoverAuditLog()
    return _FAILOVER_LOG


def tokenlab_systemone(
    state: Dict[str, Any],
    questions: Dict[str, Any],
    model: str = "Clef",
    images: Optional[List[str]] = None,
    timeout: int = 120,
) -> Dict[str, Any]:
    """Call AMD Token Lab's calibrated decision endpoint (/v1/systemone)."""
    api_key, base_url = _get_tokenlab_credentials()
    if not api_key:
        return {"ok": False, "error": "TOKENLAB_API_KEY not configured"}
    root = (base_url or "https://api.tokenlab.amd.com/v1").rstrip("/")
    url = f"{root}/systemone" if root.endswith("/v1") else f"{root}/v1/systemone"
    body: Dict[str, Any] = {"model": model, "state": state, "questions": questions}
    if images:
        body["images"] = images
    req = urllib.request.Request(
        url,
        data=json.dumps(body).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return {"ok": True, "data": json.loads(resp.read().decode("utf-8"))}
    except Exception as exc:
        return {"ok": False, "error": str(exc)}


def _get_ops_ledger():
    try:
        from src.memoryos.ops_console import OperationsLedger
    except ImportError:
        from memoryos.ops_console import OperationsLedger
    return OperationsLedger(db_path=_get_studio_db_path())


def _get_control_plane_ledger():
    try:
        from src.memoryos.control_plane import ImmutableLedger
    except ImportError:
        from memoryos.control_plane import ImmutableLedger
    return ImmutableLedger(db_path=_get_studio_db_path())


def _get_recovery_manager():
    try:
        from src.memoryos.control_plane import RecoveryManager
    except ImportError:
        from memoryos.control_plane import RecoveryManager
    return RecoveryManager(db_path=_get_studio_db_path())


def _get_capsule_engine():
    try:
        from src.memoryos.carbon_capsule import CapsuleEngine
    except ImportError:
        from memoryos.carbon_capsule import CapsuleEngine
    return CapsuleEngine(db_path=_get_studio_db_path(), ledger=_get_control_plane_ledger())


def _get_trust_receipt_store():
    try:
        from src.memoryos.trust_receipts import TrustReceiptStore
    except ImportError:
        from memoryos.trust_receipts import TrustReceiptStore
    return TrustReceiptStore(db_path=_get_studio_db_path())


def _collect_capsule_snapshots(objective: str) -> Tuple[Dict[str, Any], Dict[str, Any], List[Dict[str, Any]], Any]:
    from dataclasses import asdict

    gpu_profile = asdict(MultiGPUDetector.get_active_profile())
    models_info = _probe_model_availability()
    vault_facts: List[Dict[str, Any]] = []
    try:
        if objective.strip():
            vault_facts = _get_memory_vault().recall(objective, limit=5)
    except Exception:
        vault_facts = []
    return gpu_profile, models_info, vault_facts, _get_frank_model()


_PENDING_GATED_CHAT_CTX: Dict[str, Dict[str, Any]] = {}
_PENDING_GATED_CHAT_LOCK = threading.Lock()


def _stash_gated_chat_context(op_id: str, ctx: Dict[str, Any]) -> None:
    if not op_id:
        return
    with _PENDING_GATED_CHAT_LOCK:
        if len(_PENDING_GATED_CHAT_CTX) >= 128:
            oldest_key = next(iter(_PENDING_GATED_CHAT_CTX))
            _PENDING_GATED_CHAT_CTX.pop(oldest_key, None)
        _PENDING_GATED_CHAT_CTX[op_id] = dict(ctx)


def _pop_gated_chat_context(op_id: str) -> Optional[Dict[str, Any]]:
    if not op_id:
        return None
    with _PENDING_GATED_CHAT_LOCK:
        return _PENDING_GATED_CHAT_CTX.pop(op_id, None)


_CIRCUIT_BREAKERS: Dict[str, Any] = {}
_CB_LOCK = threading.Lock()


def _get_circuit_breaker(provider_key: str):
    try:
        from src.memoryos.control_plane import CircuitBreaker
    except ImportError:
        from memoryos.control_plane import CircuitBreaker
    key = str(provider_key or "unknown")
    with _CB_LOCK:
        cb = _CIRCUIT_BREAKERS.get(key)
        if cb is None:
            cb = CircuitBreaker(name=key)
            _CIRCUIT_BREAKERS[key] = cb
        return cb


def _list_circuit_breakers() -> List[Dict[str, Any]]:
    with _CB_LOCK:
        return [cb.status() for cb in sorted(_CIRCUIT_BREAKERS.values(), key=lambda x: x.name)]


def _reset_circuit_breaker(provider_key: Optional[str] = None) -> List[Dict[str, Any]]:
    try:
        _get_cooldown_ring().clear(provider_key)
    except Exception:
        pass
    with _CB_LOCK:
        if provider_key:
            cb = _CIRCUIT_BREAKERS.get(provider_key)
            if cb is not None:
                cb.record_success()
        else:
            for cb in _CIRCUIT_BREAKERS.values():
                cb.record_success()
        return [cb.status() for cb in sorted(_CIRCUIT_BREAKERS.values(), key=lambda x: x.name)]


def _get_declarative_plugins():
    try:
        from src.memoryos.control_plane import DeclarativePluginLoader
    except ImportError:
        from memoryos.control_plane import DeclarativePluginLoader
    loader = DeclarativePluginLoader(ledger=_get_control_plane_ledger())
    plugins_dir = REPO_ROOT / "plugins"
    if not plugins_dir.is_dir():
        plugins_dir = BUNDLE_ROOT / "plugins"
    loader.load_directory(plugins_dir)
    return loader


def _plan_studio_objective(objective: str, prefer_local: bool = False):
    from dataclasses import asdict
    try:
        from src.memoryos.ops_console import OperationsPlanner
    except ImportError:
        from memoryos.ops_console import OperationsPlanner
    gpu_profile = asdict(MultiGPUDetector.get_active_profile())
    models_info = _probe_model_availability()
    frank_pred = None
    try:
        fm = _get_frank_model()
        frank_pred = fm.predict(objective)
    except Exception:
        frank_pred = None
    vault_facts = []
    try:
        if objective.strip():
            vault_facts = _get_memory_vault().recall(objective, limit=5)
    except Exception:
        vault_facts = []
    return OperationsPlanner.plan_objective(
        objective,
        gpu_profile=gpu_profile,
        models_info=models_info,
        frank_prediction=frank_pred,
        prefer_local=prefer_local,
        vault_facts=vault_facts,
    )


def _connect_studio_sessions_db(db_path: Optional[Path] = None) -> Any:
    import sqlite3
    target_db = Path(db_path) if db_path else _get_studio_db_path()
    target_db.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target_db, timeout=2.0)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS studio_sessions (
            id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            target TEXT NOT NULL DEFAULT 'auto:d3',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS studio_messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL REFERENCES studio_sessions(id) ON DELETE CASCADE,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            reasoning TEXT DEFAULT '',
            meta_label TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS studio_sent_files (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL REFERENCES studio_sessions(id) ON DELETE CASCADE,
            filename TEXT NOT NULL,
            source TEXT NOT NULL DEFAULT 'upload',
            size_bytes INTEGER NOT NULL DEFAULT 0,
            saved_path TEXT DEFAULT '',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_studio_messages_session ON studio_messages(session_id, id)"
    )
    conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_studio_sent_files_session ON studio_sent_files(session_id, id)"
    )
    conn.commit()
    return conn


def _list_studio_sent_files(limit: int = 50, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    try:
        conn = _connect_studio_sessions_db(db_path)
        try:
            rows = conn.execute(
                """
                SELECT id, session_id, filename, source, size_bytes, saved_path, created_at
                FROM studio_sent_files
                ORDER BY id DESC
                LIMIT ?
                """,
                (max(1, min(200, int(limit))),),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
    except Exception:
        return []


_SSE_REPLAY_LOCK = threading.Lock()
_SSE_REPLAY_STREAMS: Dict[str, Dict[str, Any]] = {}


def _record_sse_event(op_id: Optional[str], event_type: str, data: Dict[str, Any]) -> int:
    if not op_id:
        return 0
    with _SSE_REPLAY_LOCK:
        entry = _SSE_REPLAY_STREAMS.get(op_id)
        if entry is None:
            if len(_SSE_REPLAY_STREAMS) >= 24:
                oldest = next(iter(_SSE_REPLAY_STREAMS))
                _SSE_REPLAY_STREAMS.pop(oldest, None)
            entry = {"op_id": op_id, "seq": 0, "done": False, "events": []}
            _SSE_REPLAY_STREAMS[op_id] = entry
        entry["seq"] += 1
        seq = entry["seq"]
        entry["events"].append({"seq": seq, "event": event_type, "data": data})
        if len(entry["events"]) > 1500:
            entry["events"] = entry["events"][-1500:]
        if event_type in ("done", "error"):
            entry["done"] = True
        return seq


def _get_sse_replay(op_id: str, after_seq: int = 0) -> Optional[Dict[str, Any]]:
    with _SSE_REPLAY_LOCK:
        entry = _SSE_REPLAY_STREAMS.get(op_id)
        if entry is None:
            return None
        evts = [e for e in entry["events"] if e["seq"] > after_seq]
        return {
            "op_id": op_id,
            "last_seq": entry["seq"],
            "done": entry["done"],
            "events": evts,
        }


def _list_studio_sessions(limit: int = 40, db_path: Optional[Path] = None) -> List[Dict[str, Any]]:
    try:
        conn = _connect_studio_sessions_db(db_path)
        try:
            rows = conn.execute(
                """
                SELECT s.id, s.title, s.target, s.created_at, s.updated_at,
                       COUNT(m.id) AS message_count
                FROM studio_sessions s
                LEFT JOIN studio_messages m ON m.session_id = s.id
                GROUP BY s.id
                ORDER BY s.updated_at DESC
                LIMIT ?
                """,
                (max(1, min(100, int(limit))),),
            ).fetchall()
            return [dict(r) for r in rows]
        finally:
            conn.close()
    except Exception:
        return []


def _get_studio_session_detail(session_id: str, db_path: Optional[Path] = None) -> Optional[Dict[str, Any]]:
    if not _SESSION_ID_RE.match(session_id or ""):
        return None
    try:
        conn = _connect_studio_sessions_db(db_path)
        try:
            sess = conn.execute(
                "SELECT id, title, target, created_at, updated_at FROM studio_sessions WHERE id = ?",
                (session_id,),
            ).fetchone()
            if not sess:
                return None
            msgs = conn.execute(
                """
                SELECT id, role, content, reasoning, meta_label, created_at
                FROM studio_messages
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()
            files = conn.execute(
                """
                SELECT id, session_id, filename, source, size_bytes, saved_path, created_at
                FROM studio_sent_files
                WHERE session_id = ?
                ORDER BY id ASC
                """,
                (session_id,),
            ).fetchall()
            return {
                "session": dict(sess),
                "messages": [dict(m) for m in msgs],
                "sent_files": [dict(f) for f in files],
            }
        finally:
            conn.close()
    except Exception:
        return None


def _upsert_studio_session(
    session_id: Optional[str] = None,
    title: Optional[str] = None,
    target: Optional[str] = None,
    db_path: Optional[Path] = None,
) -> Dict[str, Any]:
    import uuid
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc).isoformat()
    sid = str(session_id or "").strip()
    if not sid or not _SESSION_ID_RE.match(sid):
        sid = f"sess-{uuid.uuid4().hex[:12]}"
    clean_title = " ".join(str(title or "New Studio Session").split())[:72] or "New Studio Session"
    clean_target = str(target or "auto:d3").strip()[:120] or "auto:d3"

    conn = _connect_studio_sessions_db(db_path)
    try:
        existing = conn.execute("SELECT id, title FROM studio_sessions WHERE id = ?", (sid,)).fetchone()
        if existing:
            if title:
                conn.execute(
                    "UPDATE studio_sessions SET title = ?, target = ?, updated_at = ? WHERE id = ?",
                    (clean_title, clean_target, now, sid),
                )
            else:
                conn.execute(
                    "UPDATE studio_sessions SET target = ?, updated_at = ? WHERE id = ?",
                    (clean_target, now, sid),
                )
        else:
            conn.execute(
                "INSERT INTO studio_sessions (id, title, target, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (sid, clean_title, clean_target, now, now),
            )
        conn.commit()
        row = conn.execute(
            "SELECT id, title, target, created_at, updated_at FROM studio_sessions WHERE id = ?",
            (sid,),
        ).fetchone()
        return dict(row) if row else {"id": sid, "title": clean_title, "target": clean_target}
    finally:
        conn.close()


def _persist_sent_files_for_turn(
    sid: str,
    uploaded_files: Optional[List[Any]] = None,
    workspace_files: Optional[List[Any]] = None,
    has_image: bool = False,
    db_path: Optional[Path] = None,
) -> Tuple[str, List[Dict[str, Any]]]:
    """Persist uploaded files to outputs/uploads/<sid>/ and record sent files in SQLite."""
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc).isoformat()
    recorded: List[Dict[str, Any]] = []
    labels: List[str] = []

    if isinstance(uploaded_files, list):
        up_dir = REPO_ROOT / "outputs" / "uploads" / sid
        for item in uploaded_files[:12]:
            if not isinstance(item, dict):
                continue
            raw_name = Path(str(item.get("name") or "attachment.txt")).name
            safe_name = re.sub(r"[^A-Za-z0-9._-]", "_", raw_name)[:80] or "attachment.txt"
            content_str = str(item.get("content") or "")
            raw_bytes = content_str.encode("utf-8", errors="replace")
            saved_rel = ""
            try:
                up_dir.mkdir(parents=True, exist_ok=True)
                dest = up_dir / safe_name
                dest.write_bytes(raw_bytes)
                saved_rel = str(dest.relative_to(REPO_ROOT)).replace("\\", "/")
            except Exception:
                saved_rel = ""
            recorded.append({
                "filename": safe_name,
                "source": "upload",
                "size_bytes": len(raw_bytes),
                "saved_path": saved_rel,
                "created_at": now,
            })
            labels.append(f"file:{safe_name}")

    if isinstance(workspace_files, list):
        for wf in workspace_files[:20]:
            w_str = str(wf or "").strip()
            if not w_str:
                continue
            recorded.append({
                "filename": w_str,
                "source": "workspace",
                "size_bytes": 0,
                "saved_path": w_str,
                "created_at": now,
            })
            labels.append(f"ws:{w_str}")

    if has_image:
        recorded.append({
            "filename": "attached_image.png",
            "source": "image",
            "size_bytes": 0,
            "saved_path": "",
            "created_at": now,
        })
        labels.append("img:attached_image")

    if recorded:
        try:
            conn = _connect_studio_sessions_db(db_path)
            try:
                for rec in recorded:
                    conn.execute(
                        """
                        INSERT INTO studio_sent_files (session_id, filename, source, size_bytes, saved_path, created_at)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (sid, rec["filename"], rec["source"], rec["size_bytes"], rec["saved_path"], rec["created_at"]),
                    )
                conn.commit()
            finally:
                conn.close()
        except Exception:
            pass

    return "|".join(labels), recorded


def _append_studio_turn(
    session_id: Optional[str],
    target: str,
    user_text: str,
    assistant_text: str,
    reasoning: str = "",
    meta_label: str = "",
    user_meta: str = "",
    uploaded_files: Optional[List[Any]] = None,
    workspace_files: Optional[List[Any]] = None,
    has_image: bool = False,
    db_path: Optional[Path] = None,
) -> str:
    """Ensure session exists and append both user prompt (with any sent files) and assistant response atomically."""
    from datetime import datetime, timezone

    now = datetime.now(timezone.utc).isoformat()
    first_title = " ".join((user_text or "Studio Session").split())[:52] or "Studio Session"
    sess = _upsert_studio_session(session_id=session_id, title=None if session_id else first_title, target=target, db_path=db_path)
    sid = str(sess["id"])
    file_meta, _ = _persist_sent_files_for_turn(
        sid=sid,
        uploaded_files=uploaded_files,
        workspace_files=workspace_files,
        has_image=has_image,
        db_path=db_path,
    )
    effective_user_meta = user_meta or file_meta
    try:
        conn = _connect_studio_sessions_db(db_path)
        try:
            # If this session had a default placeholder title, promote first user prompt as title
            row = conn.execute("SELECT title FROM studio_sessions WHERE id = ?", (sid,)).fetchone()
            if row and row["title"] in ("New Studio Session", "Studio Session") and first_title:
                conn.execute("UPDATE studio_sessions SET title = ?, updated_at = ? WHERE id = ?", (first_title, now, sid))
            else:
                conn.execute("UPDATE studio_sessions SET updated_at = ? WHERE id = ?", (now, sid))
            conn.execute(
                "INSERT INTO studio_messages (session_id, role, content, reasoning, meta_label, created_at) VALUES (?, 'user', ?, '', ?, ?)",
                (sid, str(user_text or ""), str(effective_user_meta or ""), now),
            )
            if assistant_text:
                conn.execute(
                    "INSERT INTO studio_messages (session_id, role, content, reasoning, meta_label, created_at) VALUES (?, 'assistant', ?, ?, ?, ?)",
                    (sid, str(assistant_text), str(reasoning or ""), str(meta_label or ""), now),
                )
            conn.commit()
        finally:
            conn.close()
    except Exception:
        pass
    return sid


def _delete_studio_session(session_id: str, db_path: Optional[Path] = None) -> bool:
    if not _SESSION_ID_RE.match(session_id or ""):
        return False
    try:
        conn = _connect_studio_sessions_db(db_path)
        try:
            cur = conn.execute("DELETE FROM studio_sessions WHERE id = ?", (session_id,))
            conn.commit()
            return cur.rowcount > 0
        finally:
            conn.close()
    except Exception:
        return False


def _record_studio_inference(
    model_id: str,
    is_local_exec: bool,
    prompt_chars: int,
    latency_ms: float,
    success: bool = True,
    tokens_out: Optional[int] = None,
) -> None:
    """Persist completed Jupiter Studio turns to QuietAdvisorDB for real health/telemetry."""
    try:
        import sqlite3
        from datetime import datetime, timezone
        from src.memoryos.quiet_advisor_db import QuietAdvisorDB

        db_path = _get_studio_db_path()
        db_path.parent.mkdir(parents=True, exist_ok=True)
        try:
            db = QuietAdvisorDB(db_path)
            db.close()
        except Exception:
            pass
        if not db_path.exists():
            return
        prof = MultiGPUDetector.get_active_profile()
        used_vram = int(getattr(prof, "used_vram_mb", 0) or 0) if is_local_exec else 0
        est_tokens = max(1, int(prompt_chars // 4))
        out_toks = int(tokens_out) if (tokens_out is not None and int(tokens_out) > 0) else est_tokens
        tps = round((out_toks / max(latency_ms / 1000.0, 0.05)), 1) if success else 0.0
        with closing(sqlite3.connect(db_path, timeout=2.0)) as conn:
            conn.execute("PRAGMA busy_timeout=3000")
            conn.execute(
                """
                INSERT INTO memoryos_inference_log (
                    user_id, session_id, timestamp, model_id,
                    context_tokens_provided, context_tokens_used,
                    time_to_first_token_ms, total_latency_ms, tokens_per_second,
                    gpu_id, gpu_utilization_percent, gpu_temperature_celsius,
                    gpu_memory_used_mb, error_flag
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    "studio-user",
                    "jupiter-studio",
                    datetime.now(timezone.utc).isoformat(),
                    str(model_id or "unknown")[:120],
                    max(4096, est_tokens),
                    est_tokens,
                    round(float(latency_ms) * 0.25, 2),
                    round(float(latency_ms), 2),
                    tps,
                    "local-host" if is_local_exec else "cloud-offload",
                    float(getattr(prof, "utilization_pct", 0.0) or 0.0),
                    float(getattr(prof, "temperature_c", 0.0) or 0.0),
                    used_vram,
                    0 if success else 1,
                ),
            )
            conn.commit()
    except Exception:
        pass


def _compute_live_health(prof: Any) -> Dict[str, Any]:
    """Compute live Workstation Health Score from current GPU profile and real recent DB logs."""
    try:
        from datetime import datetime, timezone
        from quiet_advisor_detectors import InferenceLog, compute_workstation_health

        util = getattr(prof, "utilization_pct", None)
        if util is None:
            util = getattr(prof, "utilization_percent", 0.0)
        used_mb = getattr(prof, "used_vram_mb", None)
        if used_mb is None:
            used_mb = getattr(prof, "memory_used_mb", 0)
        total_mb = getattr(prof, "total_vram_mb", None)
        if total_mb is None:
            total_mb = getattr(prof, "memory_total_mb", 0)
        temp_c = getattr(prof, "temperature_c", 0.0)

        logs: List[InferenceLog] = []
        db_path = _get_studio_db_path()
        if db_path.exists():
            try:
                import sqlite3
                with closing(sqlite3.connect(db_path, timeout=1.0)) as conn:
                    rows = conn.execute(
                        "SELECT model_id, context_tokens_provided, context_tokens_used, total_latency_ms, "
                        "tokens_per_second, error_flag FROM memoryos_inference_log ORDER BY id DESC LIMIT 12"
                    ).fetchall()
                for r in rows:
                    logs.append(
                        InferenceLog(
                            timestamp=datetime.now(timezone.utc),
                            model_id=str(r[0] or "studio"),
                            context_tokens_provided=int(r[1] or 4096),
                            context_tokens_used=int(r[2] or 256),
                            time_to_first_token_ms=0.0,
                            total_latency_ms=float(r[3] or 100.0),
                            tokens_per_second=float(r[4] or 30.0),
                            gpu_utilization_percent=float(util or 0.0),
                            gpu_temperature_celsius=float(temp_c or 0.0),
                            gpu_memory_used_mb=int(used_mb or 0),
                            error_occurred=bool(r[5]),
                        )
                    )
            except Exception:
                logs = []

        if not logs:
            logs = [
                InferenceLog(
                    timestamp=datetime.now(timezone.utc),
                    model_id="live-probe",
                    context_tokens_provided=4096,
                    context_tokens_used=2048,
                    time_to_first_token_ms=0.0,
                    total_latency_ms=0.0,
                    tokens_per_second=0.0,
                    gpu_utilization_percent=float(util or 0.0),
                    gpu_temperature_celsius=float(temp_c or 0.0),
                    gpu_memory_used_mb=int(used_mb or 0),
                )
            ]

        cap = int(total_mb) if total_mb and int(total_mb) > 0 else 8192
        return compute_workstation_health(logs, vram_capacity_mb=cap)
    except Exception:
        return {"score": 100, "grade": "A", "status": "healthy", "components": {"vram_headroom": 100.0, "thermal_headroom": 100.0}}


_TELEM_RING_LOCK = threading.Lock()
_HARDWARE_TELEMETRY_RING: deque[Dict[str, Any]] = deque(maxlen=60)
_LAST_RING_SAMPLE_MONO: float = 0.0


def _percentile(sorted_vals: List[float], pct: float) -> float:
    if not sorted_vals:
        return 0.0
    if len(sorted_vals) == 1:
        return round(sorted_vals[0], 2)
    idx = (len(sorted_vals) - 1) * max(0.0, min(1.0, pct / 100.0))
    lo = int(math.floor(idx))
    hi = int(math.ceil(idx))
    if lo == hi:
        return round(sorted_vals[lo], 2)
    frac = idx - lo
    return round(sorted_vals[lo] * (1.0 - frac) + sorted_vals[hi] * frac, 2)


def _sample_hardware_telemetry(force: bool = False) -> Tuple[Dict[str, Any], List[Dict[str, Any]]]:
    """Capture live GPU/RAM sample into bounded ring buffer for Control Centre sparklines."""
    global _LAST_RING_SAMPLE_MONO
    prof = MultiGPUDetector.get_active_profile()
    footprint = _get_hardware_fabric().measure_process_footprint()
    total_vram = max(0, int(getattr(prof, "total_vram_mb", 0) or 0))
    used_vram = max(0, int(getattr(prof, "used_vram_mb", 0) or 0))
    free_vram = max(0, int(getattr(prof, "free_vram_mb", 0) or 0))
    vram_pct = round((used_vram / total_vram) * 100.0, 1) if total_vram > 0 else 0.0
    util_pct = round(float(getattr(prof, "utilization_pct", 0.0) or 0.0), 1)
    temp_raw = getattr(prof, "temperature_c", None)
    temp_c = round(float(temp_raw), 1) if isinstance(temp_raw, (int, float)) else None
    power_raw = getattr(prof, "power_watts", None)
    power_w = round(float(power_raw), 1) if isinstance(power_raw, (int, float)) else None

    current = {
        "ts": time.strftime("%H:%M:%S", time.gmtime()),
        "vendor": str(getattr(prof, "vendor", "cpu_fallback")),
        "device_name": str(getattr(prof, "device_name", "CPU Mode")),
        "telemetry_source": str(getattr(prof, "telemetry_source", "hardware_topology")),
        "total_vram_mb": total_vram,
        "used_vram_mb": used_vram,
        "free_vram_mb": free_vram,
        "vram_pct": vram_pct,
        "utilization_pct": util_pct,
        "temperature_c": temp_c,
        "power_watts": power_w,
        "process_rss_mb": float(footprint.get("process_rss_mb") or 0.0),
        "pid_compute_vram_mb": float(footprint.get("pid_compute_vram_mb") or 0.0),
        "system_ram_used_pct": float(footprint.get("system_ram_used_pct") or 0.0),
        "system_ram_available_mb": int(footprint.get("system_ram_available_mb") or 0),
        "system_ram_total_mb": int(footprint.get("system_ram_total_mb") or 0),
    }

    now_mono = time.monotonic()
    with _TELEM_RING_LOCK:
        if force or not _HARDWARE_TELEMETRY_RING or (now_mono - _LAST_RING_SAMPLE_MONO) >= 1.0:
            _HARDWARE_TELEMETRY_RING.append({
                "ts": current["ts"],
                "vram_pct": vram_pct,
                "used_vram_mb": used_vram,
                "utilization_pct": util_pct,
                "temperature_c": temp_c,
                "rss_mb": current["process_rss_mb"],
                "ram_used_pct": current["system_ram_used_pct"],
            })
            _LAST_RING_SAMPLE_MONO = now_mono
        history = list(_HARDWARE_TELEMETRY_RING)
    return current, history


def _build_live_telemetry_payload(force_sample: bool = False) -> Dict[str, Any]:
    """Assemble live GPU/load gauges, hardware sparkline history, token throughput, and latency distribution."""
    import sqlite3

    current, history = _sample_hardware_telemetry(force=force_sample)

    tps_series: List[float] = []
    inf_latencies: List[float] = []
    error_count = 0
    total_inferences = 0

    db_path = _get_studio_db_path()
    if db_path.exists():
        try:
            with closing(sqlite3.connect(db_path, timeout=1.5)) as conn:
                conn.row_factory = sqlite3.Row
                rows = conn.execute(
                    """
                    SELECT total_latency_ms, tokens_per_second, error_flag
                    FROM memoryos_inference_log
                    ORDER BY id DESC
                    LIMIT 40
                    """
                ).fetchall()
            chronological = list(reversed(rows))
            total_inferences = len(chronological)
            for r in chronological:
                lat = float(r["total_latency_ms"] or 0.0)
                tps = float(r["tokens_per_second"] or 0.0)
                err = int(r["error_flag"] or 0)
                if err:
                    error_count += 1
                if lat >= 0:
                    inf_latencies.append(round(lat, 2))
                if tps > 0:
                    tps_series.append(round(tps, 1))
        except Exception:
            pass

    # Merge recent OperationsLedger latencies when inference log is sparse
    ops_latencies: List[float] = []
    try:
        recent_ops = _get_ops_ledger().list_recent(limit=40)
        for op in reversed(recent_ops):
            lat = float(op.get("latency_ms") or 0.0)
            if lat > 0:
                ops_latencies.append(round(lat, 2))
    except Exception:
        pass

    lat_series = inf_latencies if inf_latencies else ops_latencies
    sorted_lat = sorted(lat_series)
    buckets = [
        {"label": "<50ms", "count": sum(1 for v in sorted_lat if v < 50.0)},
        {"label": "50-500ms", "count": sum(1 for v in sorted_lat if 50.0 <= v < 500.0)},
        {"label": "0.5-2s", "count": sum(1 for v in sorted_lat if 500.0 <= v < 2000.0)},
        {"label": "2-10s", "count": sum(1 for v in sorted_lat if 2000.0 <= v < 10000.0)},
        {"label": ">=10s", "count": sum(1 for v in sorted_lat if v >= 10000.0)},
    ]

    avg_tps = round(sum(tps_series) / len(tps_series), 1) if tps_series else 0.0
    peak_tps = round(max(tps_series), 1) if tps_series else 0.0
    avg_ms = round(sum(sorted_lat) / len(sorted_lat), 2) if sorted_lat else 0.0

    return {
        "ok": True,
        "current": current,
        "history": history,
        "throughput": {
            "tps_series": tps_series,
            "avg_tps": avg_tps,
            "peak_tps": peak_tps,
            "total_inferences": total_inferences,
            "error_count": error_count,
        },
        "latency": {
            "series_ms": lat_series,
            "sample_count": len(sorted_lat),
            "p50_ms": _percentile(sorted_lat, 50.0),
            "p95_ms": _percentile(sorted_lat, 95.0),
            "p99_ms": _percentile(sorted_lat, 99.0),
            "avg_ms": avg_ms,
            "min_ms": round(sorted_lat[0], 2) if sorted_lat else 0.0,
            "max_ms": round(sorted_lat[-1], 2) if sorted_lat else 0.0,
            "buckets": buckets,
        },
    }


def _probe_amd_devcloud_status() -> Dict[str, Any]:
    """Inspect local SSH public key readiness and live MI300X vLLM tunnel on :8000."""
    _, vllm_url = _get_local_vllm_credentials()
    models_resp = _http_ok(f"{vllm_url}/models", timeout=0.6)
    remote_models: List[str] = []
    if isinstance(models_resp, dict):
        for item in models_resp.get("data") or []:
            if isinstance(item, dict) and item.get("id"):
                remote_models.append(str(item["id"]))
    tunnel_active = models_resp is not None

    ssh_dir = Path.home() / ".ssh"
    pubkey_path = ssh_dir / "id_ed25519.pub"
    ssh_pubkey = ""
    for cand_key in (ssh_dir / "id_ed25519.pub", ssh_dir / "id_ecdsa.pub", ssh_dir / "id_rsa.pub"):
        if cand_key.is_file():
            try:
                lines = [ln.strip() for ln in cand_key.read_text(encoding="utf-8", errors="replace").splitlines() if ln.strip()]
                if lines:
                    pubkey_path = cand_key
                    ssh_pubkey = lines[0]
                    break
            except Exception:
                pass

    do_tok = os.getenv("DIGITALOCEAN_API_TOKEN", "").strip()
    do_token_configured = _is_configured_key(do_tok, "dop_v1_your-digitalocean-api-token-here")
    script_exists = (REPO_ROOT / "scripts" / "connect_amd_devcloud.sh").is_file()

    return {
        "ok": True,
        "tunnel_active": tunnel_active,
        "vllm_url": vllm_url,
        "remote_models": remote_models,
        "ssh_binary_found": bool(shutil.which("ssh")),
        "ssh_key_ready": bool(ssh_pubkey),
        "ssh_pubkey_path": str(pubkey_path),
        "ssh_pubkey": ssh_pubkey,
        "do_api_token_configured": do_token_configured,
        "script_path": "./scripts/connect_amd_devcloud.sh",
        "script_exists": script_exists,
        "connect_cmd": "./scripts/connect_amd_devcloud.sh <DROPLET_IP> Qwen/Qwen2.5-72B-Instruct",
        "check_cmd": "./scripts/connect_amd_devcloud.sh --check",
        "droplet_spec": {
            "size": "gpu-mi300x1-192gb-devcloud",
            "image": "amddeveloperclou-rocm102",
            "region": "atl1",
            "vram_gb": 192,
        },
    }


class JupiterStudioHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    # When set, every request must present this token (?t= once, then HttpOnly cookie or X-Studio-Token).
    access_token: Optional[str] = None


_HTML_CSP = (
    "default-src 'self'; "
    "script-src 'self' 'unsafe-inline'; "
    "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
    "font-src 'self' https://fonts.gstatic.com; "
    "img-src 'self' data: blob:; "
    "media-src 'self' blob: data:; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)


class JupiterStudioHandler(BaseHTTPRequestHandler):
    timeout = 30.0

    def _get_header(self, name: str, default: str = "") -> str:
        val = self.headers.get(name)
        if val is None:
            val = self.headers.get(name.lower())
        return str(val) if val is not None else default

    def _request_path(self) -> str:
        return urllib.parse.urlsplit(self.path or "/").path or "/"

    def _send_security_headers(self, include_csp: bool = False) -> None:
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header("Referrer-Policy", "no-referrer")
        if include_csp:
            self.send_header("Content-Security-Policy", _HTML_CSP)
        origin = self._get_header("Origin").strip()
        if origin and _is_allowed_origin(origin):
            self.send_header("Access-Control-Allow-Origin", origin)
            self.send_header("Vary", "Origin")

    def _is_loopback_bound(self) -> bool:
        srv = getattr(self, "server", None)
        addr = getattr(srv, "server_address", None)
        if not addr or not isinstance(addr, tuple):
            return True
        return _is_loopback_bind_host(str(addr[0] or ""))

    def _is_allowed_host(self, host_header: str) -> bool:
        if not host_header or not self._is_loopback_bound():
            return True
        cleaned = host_header.strip()
        if not _STRICT_HOST_RE.match(cleaned):
            return False
        try:
            parsed = urllib.parse.urlsplit(f"http://{cleaned}")
        except ValueError:
            return False
        if parsed.username is not None or parsed.password is not None or parsed.path or parsed.query or parsed.fragment:
            return False
        return (parsed.hostname or "").lower() in _LOCAL_ORIGIN_HOSTS

    def _enforce_host(self) -> bool:
        host = self._get_header("Host").strip()
        if host and not self._is_allowed_host(host):
            self._send_json({"error": "Invalid Host header for local studio server"}, status=403)
            return False
        return self._enforce_token()

    def _supplied_token(self) -> Tuple[str, bool]:
        """Return (token, came_from_query). Query wins so a fresh launch URL replaces a stale cookie."""
        query = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
        q_vals = query.get("t") or []
        if q_vals and q_vals[0]:
            return q_vals[0], True
        header_tok = self._get_header("X-Studio-Token").strip()
        if header_tok:
            return header_tok, False
        raw_cookie = self._get_header("Cookie")
        if raw_cookie:
            try:
                jar = http.cookies.SimpleCookie()
                jar.load(raw_cookie)
                morsel = jar.get(_TOKEN_COOKIE_NAME)
                if morsel is not None and morsel.value:
                    return morsel.value, False
            except http.cookies.CookieError:
                pass
        return "", False

    def _enforce_token(self) -> bool:
        expected = getattr(getattr(self, "server", None), "access_token", None)
        if not expected:
            return True
        supplied, from_query = self._supplied_token()
        if not supplied or not hmac.compare_digest(supplied.encode("utf-8"), expected.encode("utf-8")):
            self._send_json({"error": "Missing or invalid Jupiter Studio access token"}, status=401)
            return False
        if from_query and self.command == "GET":
            # Swap the URL token for an HttpOnly cookie and strip it from the address bar / history.
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", self._request_path())
            self.send_header("Set-Cookie", f"{_TOKEN_COOKIE_NAME}={expected}; HttpOnly; SameSite=Strict; Path=/")
            self.send_header("Content-Length", "0")
            self._send_security_headers()
            self.end_headers()
            return False
        return True

    def _origin_matches_host(self, origin: str) -> bool:
        """Validate Origin: loopback-only when loopback-bound, or matching Host when LAN-bound."""
        if self._is_loopback_bound():
            return _is_allowed_origin(origin)
        host_header = self._get_header("Host").strip()
        try:
            o_parsed = urllib.parse.urlsplit(origin.strip())
            h_parsed = urllib.parse.urlsplit(f"http://{host_header}") if host_header else None
        except ValueError:
            return False
        if o_parsed.scheme not in ("http", "https") or o_parsed.username is not None or o_parsed.password is not None:
            return False
        o_host = (o_parsed.hostname or "").lower()
        if o_host in _LOCAL_ORIGIN_HOSTS:
            return True
        return bool(h_parsed and o_host and o_host == (h_parsed.hostname or "").lower())

    def _enforce_origin(self) -> bool:
        if not self._enforce_host():
            return False
        origin = self._get_header("Origin").strip()
        if origin and not self._origin_matches_host(origin):
            self._send_json({"error": "Cross-origin requests are forbidden"}, status=403)
            return False
        sec_fetch_site = self._get_header("Sec-Fetch-Site").strip().lower()
        if sec_fetch_site == "cross-site":
            self._send_json({"error": "Cross-site API requests are forbidden"}, status=403)
            return False
        if not origin:
            referer = self._get_header("Referer").strip()
            if referer:
                try:
                    ref_parsed = urllib.parse.urlsplit(referer)
                    ref_origin = f"{ref_parsed.scheme}://{ref_parsed.netloc}" if ref_parsed.scheme and ref_parsed.netloc else referer
                except ValueError:
                    ref_origin = referer
                if not self._origin_matches_host(ref_origin):
                    self._send_json({"error": "Cross-origin Referer is forbidden"}, status=403)
                    return False
        return True

    def _write_bytes(self, payload: bytes) -> bool:
        try:
            self.wfile.write(payload)
            return True
        except (BrokenPipeError, ConnectionResetError, OSError):
            return False

    def _send_json(self, data: Any, status: int = 200) -> None:
        payload = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self._send_security_headers()
        self.end_headers()
        self._write_bytes(payload)

    def _read_json_body(self) -> Optional[Dict[str, Any]]:
        if "chunked" in self._get_header("Transfer-Encoding", "").lower():
            self._send_json({"error": "Chunked transfer encoding is not supported; send Content-Length"}, status=411)
            return None
        raw_len = self._get_header("Content-Length", "0").strip()
        try:
            length = int(raw_len) if raw_len else 0
        except ValueError:
            self._send_json({"error": "Invalid Content-Length header"}, status=400)
            return None
        if length < 0:
            self._send_json({"error": "Negative Content-Length header"}, status=400)
            return None
        if length > MAX_REQUEST_BODY_BYTES:
            self._send_json(
                {"error": f"Request body too large (max {MAX_REQUEST_BODY_BYTES // (1024 * 1024)} MB)"},
                status=413,
            )
            return None
        if length == 0:
            return {}
        try:
            raw = self.rfile.read(length)
        except TimeoutError:
            self._send_json({"error": "Request body timed out"}, status=408)
            return None
        if not raw:
            return {}
        try:
            decoded = raw.decode("utf-8")
            parsed = json.loads(decoded)
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send_json({"error": "Invalid JSON request body"}, status=400)
            return None
        if not isinstance(parsed, dict):
            self._send_json({"error": "JSON request body must be an object"}, status=400)
            return None
        return parsed

    def do_OPTIONS(self) -> None:
        host = self._get_header("Host").strip()
        if host and not self._is_allowed_host(host):
            self.send_response(HTTPStatus.FORBIDDEN)
            self.end_headers()
            return
        origin = self._get_header("Origin").strip()
        if origin and not _is_allowed_origin(origin):
            self.send_response(HTTPStatus.FORBIDDEN)
            self.end_headers()
            return
        self.send_response(HTTPStatus.NO_CONTENT)
        self._send_security_headers()
        self.send_header("Access-Control-Allow-Methods", "GET, POST, DELETE, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, X-Studio-Token")
        self.end_headers()

    def do_DELETE(self) -> None:
        if not self._enforce_origin():
            return
        route = self._request_path()
        if route.startswith("/api/sessions/"):
            sid = route[len("/api/sessions/"):].strip("/")
            if not _SESSION_ID_RE.match(sid):
                self._send_json({"error": "Invalid session id"}, status=400)
                return
            deleted = _delete_studio_session(sid)
            self._send_json({"deleted": deleted, "id": sid}, status=200 if deleted else 404)
            return
        if route.startswith("/api/memory/fact/"):
            raw_fid = route[len("/api/memory/fact/"):].strip("/")
            if not raw_fid.isdigit():
                self._send_json({"error": "Invalid memory fact id"}, status=400)
                return
            deleted = _get_memory_vault().forget(int(raw_fid))
            self._send_json({"deleted": deleted, "id": int(raw_fid)}, status=200 if deleted else 404)
            return
        self._send_json({"error": "Not found"}, status=404)

    def do_GET(self) -> None:
        try:
            route = self._request_path()
            if route in ("/", "/index.html"):
                if not self._enforce_host():
                    return
                payload = HTML_PAGE.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(payload)))
                self._send_security_headers(include_csp=True)
                self.end_headers()
                self._write_bytes(payload)
                return

            if route in ("/assets/jupiter_studio_icon.png", "/favicon.ico"):
                if not self._enforce_host():
                    return
                for candidate in (
                    BUNDLE_ROOT / "assets" / "jupiter_studio_icon.png",
                    APP_DIR / "assets" / "jupiter_studio_icon.png",
                    REPO_ROOT / "assets" / "jupiter_studio_icon.png",
                ):
                    if candidate.is_file():
                        payload = candidate.read_bytes()
                        self.send_response(HTTPStatus.OK)
                        self.send_header("Content-Type", "image/png")
                        self.send_header("Content-Length", str(len(payload)))
                        self.send_header("Cache-Control", "public, max-age=3600")
                        self._send_security_headers()
                        self.end_headers()
                        self._write_bytes(payload)
                        return
                self.send_response(HTTPStatus.NOT_FOUND)
                self.end_headers()
                return

            if not self._enforce_origin():
                return

            if route.startswith("/api/voice/audio/"):
                fname = Path(urllib.parse.unquote(route[len("/api/voice/audio/"):])).name
                try:
                    with urllib.request.urlopen(f"http://127.0.0.1:7870/outputs/{urllib.parse.quote(fname)}", timeout=15) as r:
                        wav = r.read()
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "audio/wav")
                    self.send_header("Content-Length", str(len(wav)))
                    self._send_security_headers()
                    self.end_headers()
                    self._write_bytes(wav)
                except Exception:
                    self._send_json({"error": "Voice Studio audio unavailable"}, status=404)
                return

            if route == "/api/video/status":
                cv = _get_cloud_video()
                status_doc = cv.get_cloud_video_status()
                status_doc["outputs"] = cv.list_generated_videos()
                status_doc["spend"] = cv.get_video_spend_ledger(_get_studio_db_path(), limit=20)
                self._send_json(status_doc)
                return

            if route == "/api/video/estimate":
                cv = _get_cloud_video()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                target = str((qs.get("target") or [f"gemini:{cv.DEFAULT_OMNI_VIDEO_MODEL}"])[0] or "").strip()
                duration = (qs.get("duration") or ["10"])[0]
                resolution = str((qs.get("resolution") or ["720p"])[0] or "720p")
                raw_cap = str((qs.get("max_budget_usd") or [""])[0] or "").strip()
                try:
                    max_budget = float(raw_cap) if raw_cap else None
                    est = cv.estimate_video_generation_cost(
                        target=target,
                        duration=duration,
                        resolution=resolution,
                        max_budget_usd=max_budget,
                    )
                    self._send_json(est)
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                return

            if route == "/api/video/ledger":
                cv = _get_cloud_video()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                limit = _safe_nonneg_int((qs.get("limit") or ["40"])[0], 40) or 40
                self._send_json(cv.get_video_spend_ledger(_get_studio_db_path(), limit=limit))
                return

            if route == "/api/video/scenes":
                cv = _get_cloud_video()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                query = str((qs.get("q") or [""])[0] or "")
                video_name = str((qs.get("video") or [""])[0] or "")
                limit = _safe_nonneg_int((qs.get("limit") or ["40"])[0], 40) or 40
                scenes = cv.search_video_scenes(_get_memory_vault(), query=query, video_name=video_name, limit=limit)
                self._send_json({"scenes": scenes})
                return

            if route == "/api/video/outputs":
                cv = _get_cloud_video()
                out_dir = cv.get_video_output_dir(create=False)
                self._send_json({"output_dir": str(out_dir), "videos": cv.list_generated_videos()})
                return

            if route.startswith("/api/video/outputs/"):
                self._serve_video_file(route[len("/api/video/outputs/"):])
                return

            if route == "/api/hf/status":
                hf = _get_hf_hub()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                live_flag = str((qs.get("live") or ["1"])[0] or "1").strip().lower() not in {"0", "false", "no"}
                self._send_json(hf.get_hf_hub_status(live_whoami=live_flag))
                return

            if route == "/api/hf/models":
                hf = _get_hf_hub()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                q_str = str((qs.get("q") or [""])[0] or "")
                task_str = str((qs.get("task") or ["8gb-gguf"])[0] or "8gb-gguf")
                sort_str = str((qs.get("sort") or ["trendingScore"])[0] or "trendingScore")
                limit_val = _safe_nonneg_int((qs.get("limit") or ["12"])[0], 12) or 12
                gguf_flag = str((qs.get("gguf_only") or ["0"])[0] or "0").strip().lower() in {"1", "true", "yes"}
                warm_flag = str((qs.get("warm_only") or ["0"])[0] or "0").strip().lower() in {"1", "true", "yes"}
                self._send_json(
                    hf.search_hf_models(
                        query=q_str,
                        task=task_str,
                        sort=sort_str,
                        limit=limit_val,
                        gguf_only=gguf_flag,
                        warm_only=warm_flag,
                    )
                )
                return

            if route == "/api/health":
                hf_mod = _get_hardware_fabric()
                self._send_json({"status": "ok", "version": "2.3.0", "footprint": hf_mod.measure_process_footprint()})
                return

            if route == "/api/telemetry/live":
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                force_flag = str((qs.get("force") or ["0"])[0] or "0").strip().lower() in {"1", "true", "yes"}
                self._send_json(_build_live_telemetry_payload(force_sample=force_flag))
                return

            if route == "/api/devcloud/status":
                self._send_json(_probe_amd_devcloud_status())
                return

            if route == "/api/fabric/status":
                hf_mod = _get_hardware_fabric()
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                probe_wsl = str((qs.get("probe_wsl") or ["0"])[0] or "0").strip().lower() in {"1", "true", "yes"}
                probe_acc = str((qs.get("probe_acc") or ["1"])[0] or "1").strip().lower() not in {"0", "false", "no"}
                self._send_json(hf_mod.get_hardware_fabric_snapshot(probe_wsl_cli=probe_wsl, probe_accelerators=probe_acc))
                return

            if route == "/api/fabric/resources":
                hf_mod = _get_hardware_fabric()
                self._send_json(hf_mod.inspect_os_resources(ollama_host=_resolve_ollama_host() or "http://127.0.0.1:11434"))
                return

            if route == "/api/gateway/status":
                cache_stats = _get_gateway_cache().stats()
                cooldowns = _get_cooldown_ring().status()
                events = _get_failover_log().list_recent(limit=20)
                self._send_json({
                    "ok": True,
                    "endpoints": {
                        "openai_v1": "/v1/chat/completions",
                        "embeddings_v1": "/v1/embeddings",
                        "anthropic_v1": "/v1/messages",
                        "models_v1": "/v1/models",
                        "mcp_stdio": "python -B -m src.memoryos.mcp_stdio",
                    },
                    "cache": cache_stats,
                    "cooldowns": cooldowns,
                    "recent_events": events,
                })
                return

            if route.startswith("/api/chat/resume/"):
                op_id = route[len("/api/chat/resume/"):].strip("/")
                qs = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query or "")
                try:
                    after_seq = int((qs.get("after") or [self.headers.get("Last-Event-ID") or "0"])[0])
                except Exception:
                    after_seq = 0
                replay = _get_sse_replay(op_id, after_seq=after_seq)
                if replay is None:
                    self._send_json({"error": "Stream not found", "op_id": op_id}, status=404)
                    return
                self._send_json(replay)
                return

            if route == "/api/sessions":
                self._send_json({"sessions": _list_studio_sessions(), "sent_files": _list_studio_sent_files()})
                return

            if route.startswith("/api/sessions/"):
                sid = route[len("/api/sessions/"):].strip("/")
                if not _SESSION_ID_RE.match(sid):
                    self._send_json({"error": "Invalid session id"}, status=400)
                    return
                detail = _get_studio_session_detail(sid)
                if not detail:
                    self._send_json({"error": "Session not found"}, status=404)
                    return
                self._send_json(detail)
                return

            if route == "/api/status":
                prof = MultiGPUDetector.get_active_profile()
                cloud = get_cloud_provider_status()
                policy = get_policy_telemetry()
                health = _compute_live_health(prof)
                self._send_json({"gpu": prof.__dict__, "cloud": cloud, "policy": policy, "health": health})
                return

            if route == "/api/models":
                verify = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query).get("verify", [""])[0] == "1"
                self._send_json(_probe_model_availability(force_refresh=verify))
                return

            if route == "/v1/models":
                now_ts = int(time.time())
                entries = [
                    "auto:d3",
                    "studio:frank",
                    "cloud:Qwen3.8-27B",
                    "cloud:Gemma-4-31B-IT",
                    "cloud:DeepSeek-V4.1-Flash",
                    "nv:meta/llama-3.3-70b-instruct",
                    "ollama:qwen2.5-coder:7b",
                    "ollama:hf.co/unsloth/Qwen3.5-4B-GGUF",
                ]
                self._send_json({
                    "object": "list",
                    "data": [
                        {"id": mid, "object": "model", "created": now_ts, "owned_by": "memoryos"}
                        for mid in entries
                    ],
                })
                return

            if route == "/api/workspace/files":
                files = scan_workspace_files(REPO_ROOT, max_files=150)
                branch = get_git_branch(REPO_ROOT)
                self._send_json({"files": files, "repo_root": str(REPO_ROOT), "git_branch": branch})
                return

            if route == "/api/memory/vault":
                vault = _get_memory_vault()
                self._send_json({
                    "facts": vault.list_facts(limit=60),
                    "summary": vault.get_summary(),
                })
                return

            if route == "/api/frank/status":
                fm = _get_frank_model()
                with _FRANK_MODEL_LOCK:
                    last_pred = dict(_LAST_FRANK_PREDICTION) if _LAST_FRANK_PREDICTION else None
                self._send_json({
                    "model": fm.model_name,
                    "version": fm.version,
                    "intents": fm.intents,
                    "ewc_protected": bool(fm._ewc_fisher is not None),
                    "last_prediction": last_pred,
                })
                return

            if route == "/api/frank/predict":
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
                query = str((qs.get("q") or qs.get("prompt") or [""])[0] or "").strip()
                self._send_json(_predict_frank_intent(query, record=bool(query)))
                return

            if route == "/api/ops/ledger":
                from dataclasses import asdict
                ledger = _get_ops_ledger()
                models_info = _probe_model_availability()
                providers = models_info.get("providers") or {}
                online = [k for k, v in providers.items() if k != "auto" and isinstance(v, dict) and v.get("ready")]
                self._send_json({
                    "runs": ledger.list_recent(limit=25),
                    "total_runs": ledger.count_runs(),
                    "resources_online": len(online),
                    "online_providers": online,
                    "hardware": asdict(MultiGPUDetector.get_active_profile()),
                })
                return

            if route.startswith("/api/ops/run/"):
                op_id = urllib.parse.unquote(route[len("/api/ops/run/"):]).strip("/")
                if not op_id:
                    self._send_json({"error": "Provide op_id"}, status=400)
                    return
                run_doc = _get_ops_ledger().get_run(op_id)
                if not run_doc:
                    self._send_json({"error": "Operation run not found", "op_id": op_id}, status=404)
                    return
                session_summary = None
                if run_doc.get("session_id"):
                    detail = _get_studio_session_detail(str(run_doc["session_id"]))
                    if detail:
                        session_summary = {
                            "session": detail.get("session"),
                            "message_count": len(detail.get("messages") or []),
                            "sent_files": detail.get("sent_files") or [],
                        }
                self._send_json({"ok": True, "run": run_doc, "session_summary": session_summary})
                return

            if route == "/api/ledger/verify":
                self._send_json(_get_control_plane_ledger().verify())
                return

            if route == "/api/ops/recovery":
                self._send_json({"recoverable": _get_recovery_manager().list_recoverable()})
                return

            if route == "/api/breakers":
                self._send_json({"breakers": _list_circuit_breakers()})
                return

            if route == "/api/plugins":
                loader = _get_declarative_plugins()
                self._send_json({
                    "loaded": [
                        {
                            "id": p.id,
                            "name": p.name,
                            "version": p.version,
                            "sdk_version": p.sdk_version,
                            "permissions": p.permissions,
                            "require_human_approval": bool(p.policies.get("require_human_approval")),
                            "operations": [op.namespaced_id for op in p.operations],
                        }
                        for p in loader.packs.values()
                    ],
                    "rejected": loader.rejected,
                })
                return

            if route == "/api/capsules/status":
                try:
                    from src.memoryos.carbon_capsule import pack_frank_weights
                except ImportError:
                    from memoryos.carbon_capsule import pack_frank_weights
                eng = _get_capsule_engine()
                summary = eng.summary()
                fm_packed = pack_frank_weights(_get_frank_model())
                self._send_json({
                    "ok": True,
                    **summary,
                    "frank_weights": {
                        "model_name": fm_packed["model_name"],
                        "version": fm_packed["version"],
                        "param_count": fm_packed["param_count"],
                        "weights_sha256": fm_packed["weights_sha256"],
                    },
                    "pending_gates": eng.list_runs(status="AWAITING_GATE", limit=20, oldest_first=True),
                    "paused_drains": eng.list_runs(status="PAUSED_DRAIN", limit=20, oldest_first=True),
                    "approved_pending_resume": eng.list_runs(status="GATE_APPROVED", limit=20, oldest_first=True),
                    "recent_capsules": eng.list_runs(limit=30),
                })
                return

            if route.startswith("/api/capsules/") and route != "/api/capsules/status":
                try:
                    from src.memoryos.carbon_capsule import is_valid_op_id
                except ImportError:
                    from memoryos.carbon_capsule import is_valid_op_id
                sub = route[len("/api/capsules/"):].strip("/")
                is_export = False
                if sub.endswith("/export"):
                    sub = sub[:-len("/export")].strip("/")
                    is_export = True
                op_id_val = urllib.parse.unquote(sub)
                if not is_valid_op_id(op_id_val):
                    self._send_json({"error": "Invalid capsule op_id"}, status=400)
                    return
                eng = _get_capsule_engine()
                if is_export:
                    cap_doc = eng.export_capsule(op_id_val)
                    if cap_doc is None:
                        self._send_json({"error": "Capsule not found", "op_id": op_id_val}, status=404)
                        return
                    qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                    if str((qs.get("download") or ["0"])[0]).strip().lower() in ("1", "true", "yes"):
                        raw_bytes = json.dumps(cap_doc, indent=2).encode("utf-8")
                        safe_fname = re.sub(r"[^A-Za-z0-9_.-]", "_", op_id_val) + ".jproof.json"
                        self.send_response(HTTPStatus.OK)
                        self.send_header("Content-Type", "application/json; charset=utf-8")
                        self.send_header("Content-Disposition", f'attachment; filename="{safe_fname}"')
                        self.send_header("Content-Length", str(len(raw_bytes)))
                        self._send_security_headers()
                        self.end_headers()
                        self._write_bytes(raw_bytes)
                        return
                    self._send_json(cap_doc)
                    return
                run_doc = eng.get_run(op_id_val)
                if run_doc is None:
                    self._send_json({"error": "Capsule not found", "op_id": op_id_val}, status=404)
                    return
                self._send_json({"ok": True, "capsule_run": run_doc})
                return

            if route == "/api/acp/manifest":
                try:
                    from src.memoryos.acp_stdio import (
                        DEFAULT_REGISTRY_MANIFEST_PATH,
                        build_acp_connector_snippets,
                        load_acp_registry_manifest,
                    )
                except ImportError:
                    from memoryos.acp_stdio import (
                        DEFAULT_REGISTRY_MANIFEST_PATH,
                        build_acp_connector_snippets,
                        load_acp_registry_manifest,
                    )
                cand_manifest = REPO_ROOT / "registry" / "jupiter-frank" / "agent.json"
                if not cand_manifest.is_file():
                    cand_manifest = DEFAULT_REGISTRY_MANIFEST_PATH
                manifest_doc = load_acp_registry_manifest(cand_manifest)
                host_hdr = self._get_header("Host").strip() or f"127.0.0.1:{PORT}"
                studio_url = f"http://{host_hdr}"
                snippets = build_acp_connector_snippets(repo_root=REPO_ROOT, studio_url=studio_url)
                self._send_json({
                    "ok": True,
                    "valid": True,
                    "manifest": manifest_doc,
                    "connectors": snippets,
                })
                return

            if route == "/api/trust-receipts":
                store = _get_trust_receipt_store()
                self._send_json({
                    "ok": True,
                    **store.summary(),
                    "recent_receipts": store.list_receipts(limit=30),
                })
                return

            if route.startswith("/api/trust-receipts/"):
                try:
                    from src.memoryos.trust_receipts import (
                        is_valid_receipt_id,
                        render_trust_receipt_markdown,
                    )
                except ImportError:
                    from memoryos.trust_receipts import (
                        is_valid_receipt_id,
                        render_trust_receipt_markdown,
                    )
                rec_id = urllib.parse.unquote(route[len("/api/trust-receipts/"):].strip("/"))
                if not is_valid_receipt_id(rec_id):
                    self._send_json({"error": "Invalid receipt_id"}, status=400)
                    return
                doc = _get_trust_receipt_store().get_receipt(rec_id)
                if doc is None:
                    self._send_json({"error": "Trust receipt not found", "receipt_id": rec_id}, status=404)
                    return
                qs = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path or "/").query)
                fmt = str((qs.get("format") or [""])[0]).strip().lower()
                if fmt in ("markdown", "md"):
                    self._send_json({
                        "ok": True,
                        "receipt_id": rec_id,
                        "markdown": render_trust_receipt_markdown(doc),
                        "receipt": doc,
                    })
                    return
                if str((qs.get("download") or ["0"])[0]).strip().lower() in ("1", "true", "yes"):
                    raw_bytes = json.dumps(doc, indent=2).encode("utf-8")
                    safe_fname = f"{rec_id}.jtrust.json"
                    self.send_response(HTTPStatus.OK)
                    self.send_header("Content-Type", "application/json; charset=utf-8")
                    self.send_header("Content-Disposition", f'attachment; filename="{safe_fname}"')
                    self.send_header("Content-Length", str(len(raw_bytes)))
                    self._send_security_headers()
                    self.end_headers()
                    self._write_bytes(raw_bytes)
                    return
                self._send_json(doc)
                return

            if route == "/api/wayback/bundles":
                try:
                    from src.memoryos.wayback_machine import list_recovered_bundles
                except ImportError:
                    from memoryos.wayback_machine import list_recovered_bundles
                bundles = list_recovered_bundles(REPO_ROOT / "memory" / "wayback")
                self._send_json({"ok": True, "bundles": bundles})
                return

            if route.startswith("/api/wayback/bundles/") and route.endswith("/export"):
                try:
                    from src.memoryos.wayback_machine import export_share_bundle
                except ImportError:
                    from memoryos.wayback_machine import export_share_bundle
                sub = route[len("/api/wayback/bundles/"):-len("/export")].strip("/")
                bundle_id = urllib.parse.unquote(sub)
                if not re.fullmatch(r"[A-Za-z0-9_-]+", bundle_id):
                    self._send_json({"ok": False, "error": "Invalid bundle_id"}, status=400)
                    return
                wayback_root = (REPO_ROOT / "memory" / "wayback").resolve()
                bundle_dir = (wayback_root / bundle_id).resolve()
                if not bundle_dir.is_relative_to(wayback_root) or not bundle_dir.is_dir():
                    self._send_json({"ok": False, "error": "Bundle not found", "bundle_id": bundle_id}, status=404)
                    return
                try:
                    export_res = export_share_bundle(bundle_dir)
                except FileNotFoundError:
                    self._send_json({"ok": False, "error": "Bundle manifest not found", "bundle_id": bundle_id}, status=404)
                    return
                zip_path = Path(export_res["zip_path"]).resolve()
                if not zip_path.is_relative_to(wayback_root) or not zip_path.is_file():
                    self._send_json({"ok": False, "error": "Export archive not found"}, status=500)
                    return
                raw_bytes = zip_path.read_bytes()
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/zip")
                self.send_header("Content-Disposition", f'attachment; filename="{bundle_id}.zip"')
                self.send_header("Content-Length", str(len(raw_bytes)))
                self._send_security_headers()
                self.end_headers()
                self._write_bytes(raw_bytes)
                return

            if route == "/api/control-plane/health":
                t0 = time.perf_counter()
                ledger_status = _get_control_plane_ledger().verify()
                loader = _get_declarative_plugins()
                vault = _get_memory_vault()
                models_info = _probe_model_availability()
                providers = models_info.get("providers") or {}
                online = [k for k, v in providers.items() if k != "auto" and isinstance(v, dict) and v.get("ready")]
                breakers = _list_circuit_breakers()
                recoverable = _get_recovery_manager().list_recoverable()
                cap_summary = _get_capsule_engine().summary()
                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                self._send_json({
                    "status": "healthy" if ledger_status.get("valid") else "degraded",
                    "latency_ms": latency_ms,
                    "recoverable_count": len(recoverable),
                    "breakers": breakers,
                    "subsystems": {
                        "planner": {"status": "healthy", "model": _get_frank_model().model_name},
                        "memory": {"status": "healthy", "facts": len(vault.list_facts(limit=100))},
                        "resources": {"status": "healthy", "online_count": len(online), "online": online},
                        "plugins": {"status": "healthy", "loaded": sorted(loader.packs.keys()), "rejected": len(loader.rejected)},
                        "ledger": {"status": "healthy" if ledger_status.get("valid") else "tampered", **ledger_status},
                        "capsules": {
                            "status": "draining" if cap_summary["drain"]["draining"] else "healthy",
                            "total": cap_summary["total_capsules"],
                            "awaiting_gate": cap_summary["awaiting_gate_count"],
                            "paused_drain": cap_summary["paused_drain_count"],
                        },
                    },
                })
                return

            self._send_json({"error": "Not found"}, status=404)
        except Exception:
            self._send_json({"error": "Internal server error"}, status=500)

    def do_POST(self) -> None:
        if not self._enforce_origin():
            return
        body = self._read_json_body()
        if body is None:
            return

        route = self._request_path()

        if route == "/api/chat/stream":
            self._handle_chat_stream(body)
            return

        if route == "/v1/chat/completions":
            self._handle_openai_v1_chat(body)
            return

        if route == "/v1/messages":
            self._handle_anthropic_v1_messages(body)
            return

        if route == "/v1/messages/count_tokens":
            self._handle_anthropic_v1_count_tokens(body)
            return

        if route == "/v1/embeddings":
            self._handle_openai_v1_embeddings(body)
            return

        try:
            if route == "/api/workspace/copilot-bundle":
                goal = str(body.get("goal") or "")
                raw_files = body.get("files")
                if raw_files is not None and not isinstance(raw_files, list):
                    self._send_json({"error": "'files' must be a list of relative paths"}, status=400)
                    return
                advice = str(body.get("advice") or "")
                bundle = export_copilot_bundle(
                    REPO_ROOT,
                    user_goal=goal,
                    selected_files=raw_files or None,
                    assistant_advice=advice,
                )
                self._send_json({"bundle": bundle})
                return

            if route == "/api/workspace/pack":
                raw_files = body.get("files")
                if raw_files is not None and not isinstance(raw_files, list):
                    self._send_json({"error": "'files' must be a list of relative paths"}, status=400)
                    return
                pack = pack_workspace_context(REPO_ROOT, selected_files=raw_files or None)
                self._send_json(pack)
                return

            if route == "/api/workspace/index":
                try:
                    bridge = _get_local_context_bridge()
                    self._send_json({"ok": True, **bridge.index_workspaces()})
                except (FileNotFoundError, urllib.error.URLError, OSError) as exc:
                    self._send_json({"ok": False, "error": f"Workspace index unavailable: {exc}"}, status=503)
                return

            if route == "/api/workspace/search":
                query_txt = str(body.get("query") or body.get("prompt") or "").strip()
                if not query_txt:
                    self._send_json({"error": "Provide a non-empty query"}, status=400)
                    return
                top_k = max(1, min(10, _safe_nonneg_int(body.get("top_k"), 3) or 3))
                try:
                    bridge = _get_local_context_bridge()
                    self._send_json({"ok": True, **bridge.query(query_txt, top_k=top_k)})
                except (FileNotFoundError, urllib.error.URLError, OSError) as exc:
                    self._send_json({"ok": False, "error": f"Workspace search unavailable: {exc}"}, status=503)
                return

            if route == "/api/speculate":
                self._send_json(_run_live_speculation(body))
                return

            if route == "/api/sessions":
                sess = _upsert_studio_session(
                    session_id=body.get("id"),
                    title=body.get("title"),
                    target=body.get("target"),
                )
                self._send_json({"session": sess})
                return

            if route == "/api/memory/remember":
                topic = str(body.get("topic") or "general")
                content = str(body.get("content") or "").strip()
                tags = str(body.get("tags") or "")
                importance = body.get("importance", 1.0)
                if not content:
                    self._send_json({"error": "Memory content cannot be empty"}, status=400)
                    return
                fact = _get_memory_vault().remember(topic=topic, content=content, tags=tags, importance=float(importance))
                self._send_json({"fact": fact})
                return

            if route == "/api/memory/reclaim":
                try:
                    from src.memoryos.memory_keeper import reclaim_memory
                except ImportError:
                    from memoryos.memory_keeper import reclaim_memory
                report = reclaim_memory(ollama_host=_resolve_ollama_host() or "http://127.0.0.1:11434")
                _get_memory_vault().record_energy_event(
                    event_type="vram_reclaim",
                    vram_reclaimed_mb=report.get("vram_freed_mb", 0),
                    details=f"unloaded={report.get('unloaded_models', [])}",
                )
                self._send_json(report)
                return

            if route == "/api/fabric/wsl-pin":
                hf_mod = _get_hardware_fabric()
                raw_procs = body.get("processors", 4)
                try:
                    pin_res = hf_mod.pin_wsl2_sidecar_processors(processors=int(raw_procs))
                except (TypeError, ValueError) as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                    return
                self._send_json(pin_res)
                return

            if route == "/api/fabric/resources/shed":
                hf_mod = _get_hardware_fabric()
                raw_targets = body.get("targets")
                if isinstance(raw_targets, list):
                    tlist = [str(t) for t in raw_targets if isinstance(t, (str, int))]
                elif isinstance(body.get("target"), str) and body.get("target"):
                    tlist = [str(body.get("target"))]
                else:
                    self._send_json({"ok": False, "error": "Provide 'target' or non-empty 'targets' list."}, status=400)
                    return
                try:
                    shed_res = hf_mod.shed_os_resources(
                        target_ids=tlist,
                        ollama_host=_resolve_ollama_host() or "http://127.0.0.1:11434",
                    )
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                    return
                _get_memory_vault().record_energy_event(
                    event_type="os_resource_shed",
                    vram_reclaimed_mb=shed_res.get("vram_freed_mb", 0),
                    details=f"shed={shed_res.get('shed_targets', [])}; ram_freed_mb={shed_res.get('ram_freed_mb', 0)}",
                )
                self._send_json(shed_res)
                return

            if route == "/api/gateway/cache/clear":
                removed = _get_gateway_cache().clear()
                self._send_json({"ok": True, "cleared": removed})
                return

            if route == "/api/memory/train":
                global _SPEC_MODEL
                raw_samples = body.get("samples")
                new_episodes = None
                if isinstance(raw_samples, list) and raw_samples:
                    new_episodes = []
                    for item in raw_samples:
                        if isinstance(item, dict) and isinstance(item.get("features"), dict):
                            new_episodes.append((item["features"], float(item.get("label", 1.0))))
                res = _get_memory_vault().train_continual_model(
                    new_episodes=new_episodes,
                    epochs=_safe_nonneg_int(body.get("epochs"), 60) or 60,
                    seed_defaults=bool(body.get("seed_defaults", True)),
                )
                if res.get("trained"):
                    with _SPEC_MODEL_LOCK:
                        _SPEC_MODEL = None
                self._send_json(res)
                return

            if route == "/api/memory/audit":
                try:
                    from src.memoryos.memory_keeper import run_anti_forgetting_audit
                except ImportError:
                    from memoryos.memory_keeper import run_anti_forgetting_audit
                self._send_json(run_anti_forgetting_audit())
                return

            if route == "/api/frank/teach":
                global _FRANK_MODEL
                try:
                    from src.memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, FRANK_INTENTS, TRAINING_CURRICULUM
                except ImportError:
                    from memoryos.frank import DEFAULT_FRANK_WEIGHTS_PATH, FRANK_INTENTS, TRAINING_CURRICULUM
                teach_prompt = str(body.get("prompt") or "").strip()
                teach_intent = str(body.get("intent") or "").strip()
                if not teach_prompt or teach_intent not in FRANK_INTENTS:
                    self._send_json({"error": f"Provide non-empty prompt and intent in {list(FRANK_INTENTS)}"}, status=400)
                    return
                use_agem = bool(body.get("use_agem", True))
                with _FRANK_MODEL_LOCK:
                    fm = _get_frank_model()
                    res = fm.fit_continual(
                        [(teach_prompt, teach_intent)] * 4,
                        replay_samples=TRAINING_CURRICULUM,
                        epochs=45,
                        lr=0.25,
                        ewc_lambda=6.0,
                        use_agem=use_agem,
                    )
                    fm.version = "1.0.0-taught"
                    try:
                        fm.save(DEFAULT_FRANK_WEIGHTS_PATH)
                    except OSError:
                        pass
                self._send_json({"taught": True, "intent": teach_intent, **res})
                return

            if route == "/api/frank/predict":
                query = str(body.get("prompt") or body.get("q") or "").strip()
                self._send_json(_predict_frank_intent(query, record=bool(query)))
                return

            if route == "/api/ops/plan":
                objective = str(body.get("objective") or body.get("prompt") or "").strip()
                if not objective:
                    self._send_json({"error": "Provide a non-empty objective"}, status=400)
                    return
                prefer_local = bool(body.get("prefer_local", False))
                plan = _plan_studio_objective(objective, prefer_local=prefer_local)
                self._send_json(plan.to_dict())
                return

            if route == "/api/ops/dispatch":
                objective = str(body.get("objective") or body.get("prompt") or "").strip()
                if not objective:
                    self._send_json({"error": "Provide a non-empty objective"}, status=400)
                    return
                prefer_local = bool(body.get("prefer_local", False))
                dry_run = bool(body.get("dry_run", False))
                execute_model = bool(body.get("execute_model", False))
                t0 = time.perf_counter()
                cap_begun: Optional[Dict[str, Any]] = None
                if not dry_run:
                    try:
                        gpu_s, mod_s, vlt_s, fm_inst = _collect_capsule_snapshots(objective)
                        cap_begun = _get_capsule_engine().begin_run(
                            objective,
                            frank_model=fm_inst,
                            requested_target="auto:d3",
                            prefer_local=prefer_local,
                            require_gate=False,
                            honor_drain=False,
                            gpu_profile=gpu_s,
                            models_info=mod_s,
                            vault_facts=vlt_s,
                        )
                        plan = cap_begun["plan"]
                    except Exception:
                        cap_begun = None
                        plan = _plan_studio_objective(objective, prefer_local=prefer_local)
                else:
                    plan = _plan_studio_objective(objective, prefer_local=prefer_local)
                preflight_results: Dict[str, Any] = {}
                trace_lines: List[str] = [
                    f"1. Frank-v1 intent='{plan.intent}' ({round(plan.intent_confidence * 100, 1)}% conf)",
                    f"2. Hardware guard={plan.hardware_guard} (free_vram={plan.local_vram_free_mb} MB)",
                    f"3. Primary route={plan.primary_target} ({plan.primary_tier})",
                ]
                if "reclaim_vram_and_ram" in plan.preflight_actions and not dry_run:
                    try:
                        from src.memoryos.memory_keeper import reclaim_memory
                    except ImportError:
                        from memoryos.memory_keeper import reclaim_memory
                    reclaim_res = reclaim_memory(ollama_host=_resolve_ollama_host())
                    preflight_results["reclaim_vram_and_ram"] = reclaim_res
                    trace_lines.append(f"4. Preflight VRAM reclaim freed {reclaim_res.get('vram_freed_mb', 0)} MB")

                executed_target = plan.primary_target
                model_used = executed_target
                status = "COMPLETE"
                content = ""
                exec_artifact: Optional[Dict[str, Any]] = None
                if dry_run:
                    content = f"[DRY-RUN PLAN] {plan.rationale}"
                    status = "planned"
                    model_used = f"dry-run:{plan.primary_target}"
                    trace_lines.append("4. Dry-run mode active (no external execution)")
                elif execute_model and executed_target != "studio:frank":
                    try:
                        gw_out = self._execute_gateway_completion(executed_target, objective, [], use_cache=False)
                        content = str(gw_out.get("content") or "")
                        model_used = f"{gw_out.get('provider_key', 'gateway')}:{gw_out.get('model_name', executed_target)}"
                        if gw_out.get("degraded"):
                            executed_target = model_used
                        exec_artifact = {
                            "type": "execution",
                            "label": model_used,
                            "detail": f"degraded={bool(gw_out.get('degraded'))}; latency={gw_out.get('latency_ms', 0)} ms",
                        }
                        trace_lines.append(
                            f"4. Live gateway execution -> {model_used} "
                            f"(degraded={bool(gw_out.get('degraded'))}, latency={gw_out.get('latency_ms', 0)} ms)"
                        )
                    except Exception as gw_exc:
                        status = "FAILED"
                        content = f"[Error: {gw_exc}]"
                        trace_lines.append(f"4. Gateway execution failed: {gw_exc}")
                else:
                    planned_target = executed_target
                    try:
                        prompt_in = (
                            objective
                            if planned_target == "studio:frank"
                            else f"Operational Dispatch ({plan.intent} -> {planned_target}): {objective}"
                        )
                        frank_res = _run_frank_turn(prompt_in)
                        if isinstance(frank_res, dict):
                            content = str(frank_res.get("content") or "")
                            pred = frank_res.get("prediction") or {}
                            if pred:
                                trace_lines.append(
                                    f"4. Frank local execution ({pred.get('intent', plan.intent)} "
                                    f"{round(float(pred.get('confidence', plan.intent_confidence)) * 100, 1)}% in "
                                    f"{pred.get('latency_us', 0)} us)"
                                )
                        else:
                            content = str(frank_res or "")
                        executed_target = "studio:frank"
                        if planned_target == "studio:frank":
                            model_used = "Frank-v1"
                        else:
                            model_used = f"Frank-v1 (planned: {planned_target})"
                            trace_lines.append(
                                f"5. Executed locally on Frank-v1 (planned route: {planned_target}; pass execute_model=true for external gateway)"
                            )
                    except Exception as exc:
                        executed_target = "studio:frank"
                        frank_res = _run_frank_turn(objective)
                        content = str(frank_res.get("content") if isinstance(frank_res, dict) else frank_res)
                        model_used = "Frank-v1"
                        trace_lines.append(f"4. Fallback to Frank-v1 after error: {exc}")

                latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
                if not dry_run and not (execute_model and plan.primary_target != "studio:frank"):
                    _record_studio_inference(
                        model_used,
                        True,
                        len(objective),
                        latency_ms,
                        success=True,
                        tokens_out=max(1, len(content) // 4) if content else 0,
                    )
                reasoning_trace = "\n".join(trace_lines)
                merkle_root = ""
                if cap_begun is not None:
                    try:
                        sealed_doc = _get_capsule_engine().seal_output(
                            plan.op_id,
                            executed_target=executed_target,
                            model_used=model_used,
                            status=status,
                            content=content,
                            reasoning_trace=reasoning_trace,
                            latency_ms=latency_ms,
                        )
                        merkle_root = str(sealed_doc.get("merkle_root") or "")
                    except Exception:
                        merkle_root = ""
                artifacts: List[Dict[str, Any]] = [
                    {
                        "type": "plan",
                        "label": f"Plan {plan.op_id}",
                        "detail": f"{plan.intent} -> {plan.primary_target}",
                    }
                ]
                if merkle_root:
                    artifacts.append({
                        "type": "capsule",
                        "label": f"Merkle {merkle_root[:12]}",
                        "detail": f"Sealed Carbon Capsule {plan.op_id}",
                    })
                if exec_artifact:
                    artifacts.append(exec_artifact)
                if preflight_results:
                    artifacts.append({
                        "type": "preflight",
                        "label": "Preflight Actions",
                        "detail": json.dumps(preflight_results)[:220],
                    })
                _get_ops_ledger().record_run(
                    plan,
                    executed_target=executed_target,
                    status=status,
                    latency_ms=latency_ms,
                    output_preview=content[:4000],
                    reasoning_trace=reasoning_trace,
                    artifacts=artifacts,
                    model_used=model_used,
                )
                self._send_json({
                    "op_id": plan.op_id,
                    "plan": plan.to_dict(),
                    "executed_target": executed_target,
                    "model_used": model_used,
                    "preflight_results": preflight_results,
                    "content": content,
                    "reasoning_trace": reasoning_trace,
                    "artifacts": artifacts,
                    "status": status,
                    "latency_ms": latency_ms,
                    "merkle_root": merkle_root,
                    "capsule_sealed": bool(merkle_root),
                })
                return

            if route == "/api/capsules/dispatch":
                self._handle_capsule_dispatch(body)
                return

            if route == "/api/capsules/gate/decide":
                self._handle_capsule_gate_decide(body)
                return

            if route == "/api/capsules/drain":
                self._handle_capsule_drain(body)
                return

            if route == "/api/capsules/resume":
                self._handle_capsule_resume(body)
                return

            if route == "/api/capsules/verify":
                self._handle_capsule_verify(body)
                return

            if route == "/api/trust-receipts/verify":
                self._handle_trust_receipt_verify(body)
                return

            if route == "/api/trust-receipts/from-capsule":
                self._handle_trust_receipt_from_capsule(body)
                return

            if route == "/api/issues/fix":
                self._handle_issue_fix(body)
                return

            if route == "/api/wayback/scan":
                try:
                    from src.memoryos.wayback_machine import scan_cdx
                except ImportError:
                    from memoryos.wayback_machine import scan_cdx
                url_or_domain = str(body.get("url_or_domain") or "").strip()
                if not url_or_domain:
                    self._send_json({"ok": False, "error": "url_or_domain is required"}, status=400)
                    return
                match_type = str(body.get("match_type") or "prefix").strip() or "prefix"
                from_year = str(body.get("from_year") or "").strip()
                to_year = str(body.get("to_year") or "").strip()
                media_filter = str(body.get("media_filter") or "all").strip() or "all"
                try:
                    limit = int(body.get("limit") or 100)
                except (TypeError, ValueError):
                    limit = 100
                limit = max(1, min(limit, 500))
                res = scan_cdx(
                    url_or_domain,
                    match_type=match_type,
                    from_year=from_year,
                    to_year=to_year,
                    media_filter=media_filter,
                    limit=limit,
                )
                self._send_json(res)
                return

            if route == "/api/wayback/recover":
                try:
                    from src.memoryos.wayback_machine import recover_snapshots
                except ImportError:
                    from memoryos.wayback_machine import recover_snapshots
                snapshots = body.get("snapshots")
                if not isinstance(snapshots, list) or not snapshots:
                    self._send_json({"ok": False, "error": "Provide a non-empty snapshots list"}, status=400)
                    return
                domain_label = str(body.get("domain_label") or "").strip()
                download_media = bool(body.get("download_media", True))
                res = recover_snapshots(
                    snapshots,
                    domain_label=domain_label,
                    download_media=download_media,
                )
                self._send_json(res)
                return

            if route == "/api/wayback/summarize":
                try:
                    from src.memoryos.wayback_machine import (
                        extract_preserved_info,
                        summarize_with_mistral,
                    )
                except ImportError:
                    from memoryos.wayback_machine import (
                        extract_preserved_info,
                        summarize_with_mistral,
                    )
                domain = str(body.get("domain") or "").strip()
                prefer_nim = bool(body.get("prefer_nim", True))
                preserved_info = body.get("preserved_info")
                html_text = body.get("html_text")
                if isinstance(preserved_info, dict):
                    info_payload = preserved_info
                elif isinstance(html_text, str) and html_text.strip():
                    info_payload = extract_preserved_info(html_text, base_url=domain)
                else:
                    self._send_json({"ok": False, "error": "Provide html_text or preserved_info"}, status=400)
                    return
                res = summarize_with_mistral(info_payload, domain=domain, prefer_nim=prefer_nim)
                res["preserved_info"] = info_payload
                self._send_json(res)
                return

            if route == "/api/ops/recovery/dismiss":
                op_id = str(body.get("operation_id") or "").strip()
                if not op_id:
                    self._send_json({"error": "Provide non-empty operation_id"}, status=400)
                    return
                ok = _get_recovery_manager().dismiss_operation(op_id, ledger=_get_control_plane_ledger())
                self._send_json({"dismissed": ok, "operation_id": op_id})
                return

            if route == "/api/breakers/reset":
                prov = str(body.get("provider") or "").strip() or None
                breakers = _reset_circuit_breaker(prov)
                _get_control_plane_ledger().append({"event": "circuit_breaker_reset", "provider": prov or "all"})
                self._send_json({"reset": True, "breakers": breakers})
                return

            if route == "/api/plugins/execute":
                try:
                    from src.memoryos.control_plane import ApprovalRequiredError, BudgetExceededError
                except ImportError:
                    from memoryos.control_plane import ApprovalRequiredError, BudgetExceededError
                op_name = str(body.get("operation") or "").strip()
                if not op_name:
                    self._send_json({"error": "Provide non-empty operation (e.g. security_pack.secret_scan)"}, status=400)
                    return
                approved = bool(body.get("approved", False))
                inputs = body.get("inputs") if isinstance(body.get("inputs"), dict) else {}
                loader = _get_declarative_plugins()
                try:
                    out = loader.execute_operation(op_name, inputs, approved=approved, workspace_root=REPO_ROOT)
                    self._send_json(out)
                except ApprovalRequiredError as exc:
                    self._send_json(
                        {"approval_required": True, "operation": op_name, "error": str(exc)},
                        status=409,
                    )
                except KeyError as exc:
                    self._send_json({"error": str(exc)}, status=404)
                except BudgetExceededError as exc:
                    self._send_json({"error": str(exc), "metric": exc.metric}, status=408)
                except PermissionError as exc:
                    self._send_json({"error": str(exc)}, status=403)
                return

            if route == "/api/voice/speak":
                text = str(body.get("text") or "").strip()[:1500]
                if not text:
                    self._send_json({"error": "Provide text to speak"}, status=400)
                    return
                payload = json.dumps({
                    "mode": str(body.get("mode") or "custom_voice"),
                    "speaker": str(body.get("speaker") or "Ryan"),
                    "text": text,
                }).encode("utf-8")
                req = urllib.request.Request(
                    "http://127.0.0.1:7870/api/voice/speak",
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=180) as r:
                        res = json.loads(r.read().decode("utf-8"))
                    if res.get("filename"):
                        res["audio_url"] = f"/api/voice/audio/{res['filename']}"
                    self._send_json(res)
                except Exception as exc:
                    try:
                        try:
                            from src.memoryos.integrations.riva_voice import RivaVoiceClient
                        except ImportError:
                            from memoryos.integrations.riva_voice import RivaVoiceClient
                        riva = RivaVoiceClient(enable_nim_http=True)
                        if riva.riva_available or riva.nim_available:
                            out_dir = REPO_ROOT / "outputs" / "voice"
                            out_dir.mkdir(parents=True, exist_ok=True)
                            fname = f"nim_tts_{int(time.time() * 1000)}.wav"
                            wav = riva.text_to_speech(text, save_path=str(out_dir / fname))
                            if wav:
                                self._send_json({"ok": True, "filename": fname, "audio_url": f"/api/voice/audio/{fname}", "backend": "nvidia_nim"})
                                return
                    except Exception:
                        pass
                    self._send_json({"fallback": True, "error": f"Voice Studio offline ({exc})"})
                return

            if route == "/api/video/analyze":
                self._handle_video_analyze(body)
                return

            if route == "/api/video/generate":
                self._handle_video_generate(body)
                return

            if route == "/api/hf/ollama-pull":
                hf = _get_hf_hub()
                repo_id = str(body.get("repo_id") or "").strip()
                if not repo_id:
                    self._send_json({"ok": False, "error": "repo_id is required."}, status=400)
                    return
                try:
                    res = hf.pull_hf_gguf_to_ollama(repo_id=repo_id)
                    self._send_json(res)
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                except RuntimeError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=503)
                return

            if route == "/api/chat":
                self._handle_chat_sync(body)
                return

            self._send_json({"error": "Unknown endpoint"}, status=404)
        except Exception:
            self._send_json({"error": "Internal server error"}, status=500)

    def _serve_video_file(self, raw_subpath: str) -> None:
        cv = _get_cloud_video()
        fname = urllib.parse.unquote(raw_subpath or "")
        safe_path = cv.resolve_safe_video_path(fname)
        if safe_path is None:
            self._send_json({"error": "Invalid video filename"}, status=400)
            return
        if not safe_path.is_file():
            self._send_json({"error": "Video file not found"}, status=404)
            return

        total_size = int(safe_path.stat().st_size)
        range_hdr = self._get_header("Range").strip()
        start = 0
        end = max(0, total_size - 1)
        partial = False

        if range_hdr:
            m = re.match(r"^bytes=(\d*)-(\d*)$", range_hdr.split(",", 1)[0].strip())
            if not m or (not m.group(1) and not m.group(2)) or total_size == 0:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{total_size}")
                self._send_security_headers()
                self.end_headers()
                return
            if m.group(1):
                start = int(m.group(1))
                end = int(m.group(2)) if m.group(2) else (total_size - 1)
            else:
                suffix_len = int(m.group(2))
                start = max(0, total_size - suffix_len)
                end = total_size - 1
            if start >= total_size or end < start:
                self.send_response(HTTPStatus.REQUESTED_RANGE_NOT_SATISFIABLE)
                self.send_header("Content-Range", f"bytes */{total_size}")
                self._send_security_headers()
                self.end_headers()
                return
            end = min(end, total_size - 1)
            partial = True

        content_len = max(0, end - start + 1) if total_size > 0 else 0
        self.send_response(HTTPStatus.PARTIAL_CONTENT if partial else HTTPStatus.OK)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(content_len))
        if partial:
            self.send_header("Content-Range", f"bytes {start}-{end}/{total_size}")
        self._send_security_headers()
        self.end_headers()

        if content_len == 0:
            return
        with safe_path.open("rb") as fh:
            fh.seek(start)
            remaining = content_len
            while remaining > 0:
                chunk = fh.read(min(65536, remaining))
                if not chunk:
                    break
                if not self._write_bytes(chunk):
                    break
                remaining -= len(chunk)

    def _handle_video_analyze(self, body: Dict[str, Any]) -> None:
        cv = _get_cloud_video()
        raw_frames = body.get("frames")
        sanitized_frames: List[Dict[str, Any]] = []
        if raw_frames is not None:
            if not isinstance(raw_frames, list):
                self._send_json({"ok": False, "error": "'frames' must be a list"}, status=400)
                return
            for idx, item in enumerate(raw_frames[:32]):
                if not isinstance(item, dict):
                    continue
                raw_uri = item.get("data_uri") or item.get("image_base64")
                if not raw_uri:
                    continue
                try:
                    clean_uri = _sanitize_image_url(raw_uri)
                except ValueError as exc:
                    self._send_json({"ok": False, "error": str(exc)}, status=400)
                    return
                if not clean_uri:
                    continue
                frame_entry: Dict[str, Any] = {
                    "timestamp_s": float(item.get("timestamp_s", idx * 2.0) or 0.0),
                    "data_uri": clean_uri,
                    "metrics": item.get("metrics") if isinstance(item.get("metrics"), dict) else {},
                }
                if item.get("mse_delta") is not None:
                    frame_entry["mse_delta"] = item.get("mse_delta")
                sanitized_frames.append(frame_entry)

        video_path = str(body.get("video_path") or "").strip() or None
        if not sanitized_frames and not video_path:
            self._send_json({"ok": False, "error": "Provide sampled video frames or a local video_path."}, status=400)
            return

        video_name = str(body.get("video_name") or (Path(video_path).name if video_path else "clip.mp4")).strip() or "clip.mp4"
        target = str(body.get("target") or cv.DEFAULT_VIDEO_ANALYZE_TARGET).strip()
        prompt_hint = str(body.get("prompt_hint") or "").strip()
        try:
            mse_threshold = float(body.get("mse_threshold", 12.0) or 12.0)
            delta_threshold = float(body.get("delta_threshold", 0.08) or 0.08)
        except (TypeError, ValueError):
            self._send_json({"ok": False, "error": "Invalid frame delta threshold."}, status=400)
            return

        max_cloud_frames = _safe_nonneg_int(body.get("max_cloud_frames"), 8) or 8
        save_to_vault = bool(body.get("save_to_vault", True))

        try:
            res = cv.analyze_video_frames_cloud(
                frames=sanitized_frames or None,
                video_path=video_path,
                video_name=video_name,
                target=target,
                prompt_hint=prompt_hint,
                mse_threshold=mse_threshold,
                delta_threshold=delta_threshold,
                max_cloud_frames=max_cloud_frames,
                save_to_vault=save_to_vault,
                vault=_get_memory_vault(),
                ledger=_get_control_plane_ledger(),
            )
            _record_studio_inference(res.get("model", target), False, len(video_name), res.get("total_ms", 0.0), success=True)
            self._send_json(res)
        except (ValueError, FileNotFoundError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
        except Exception as exc:
            msg = cv.sanitize_video_error(exc)
            missing = "not configured" in msg.lower()
            self._send_json(
                {"ok": False, "missing_key": missing, "error": msg},
                status=503 if missing else 502,
            )

    def _handle_video_generate(self, body: Dict[str, Any]) -> None:
        cv = _get_cloud_video()
        prompt = str(body.get("prompt") or "").strip()
        if not prompt:
            self._send_json({"ok": False, "error": "Video generation prompt cannot be empty."}, status=400)
            return

        try:
            first_frame = _sanitize_image_url(body.get("first_frame_data_uri")) if body.get("first_frame_data_uri") else None
            last_frame = _sanitize_image_url(body.get("last_frame_data_uri")) if body.get("last_frame_data_uri") else None
            raw_refs = body.get("reference_images")
            if raw_refs is not None and not isinstance(raw_refs, list):
                self._send_json({"ok": False, "error": "'reference_images' must be a list"}, status=400)
                return
            refs: List[str] = []
            for item in (raw_refs or [])[:6]:
                if item:
                    cleaned = _sanitize_image_url(item)
                    if cleaned:
                        refs.append(cleaned)
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
            return

        target = str(body.get("target") or "").strip() or None
        model = str(body.get("model") or cv.DEFAULT_OMNI_VIDEO_MODEL).strip()
        aspect_ratio = str(body.get("aspect_ratio") or "16:9").strip()
        resolution = str(body.get("resolution") or "720p").strip()
        duration = body.get("duration", 10)
        prev_id = str(body.get("previous_interaction_id") or "").strip() or None

        raw_cap = body.get("max_budget_usd")
        max_budget_usd: Optional[float] = None
        if raw_cap is not None and str(raw_cap).strip() != "":
            if isinstance(raw_cap, bool):
                self._send_json({"ok": False, "error": "Invalid max_budget_usd value."}, status=400)
                return
            try:
                max_budget_usd = float(raw_cap)
            except (TypeError, ValueError):
                self._send_json({"ok": False, "error": "Invalid max_budget_usd value."}, status=400)
                return

        try:
            res = cv.generate_video_cloud(
                prompt=prompt,
                model=model,
                aspect_ratio=aspect_ratio,
                resolution=resolution,
                duration=duration,
                first_frame_data_uri=first_frame,
                last_frame_data_uri=last_frame,
                reference_images=refs or None,
                previous_interaction_id=prev_id,
                vault=_get_memory_vault(),
                target=target,
                max_budget_usd=max_budget_usd,
                ledger=_get_control_plane_ledger(),
            )
            _record_studio_inference(res.get("model", model), False, len(prompt), res.get("elapsed_ms", 0.0), success=True)
            self._send_json(res)
        except cv.VideoBudgetExceededError as exc:
            self._send_json(
                {
                    "ok": False,
                    "budget_exceeded": True,
                    "estimated_cost_usd": exc.estimated_cost_usd,
                    "max_budget_usd": exc.max_budget_usd,
                    "error": str(exc),
                },
                status=400,
            )
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
        except Exception as exc:
            msg = cv.sanitize_video_error(exc)
            missing = (
                "not configured" in msg.lower()
                or "GEMINI_API_KEY" in msg
                or "FAL_KEY" in msg
                or "REPLICATE_API_TOKEN" in msg
                or "HF_TOKEN" in msg
            )
            payload: Dict[str, Any] = {"ok": False, "error": msg}
            if missing:
                payload["missing_key"] = True
                if "FAL_KEY" in msg:
                    payload["setup_hint"] = (
                        "Add FAL_KEY=your_fal_key to .env and restart Jupiter Studio (0 MB local VRAM)."
                    )
                elif "REPLICATE_API_TOKEN" in msg:
                    payload["setup_hint"] = (
                        "Add REPLICATE_API_TOKEN=your_token to .env and restart Jupiter Studio (0 MB local VRAM)."
                    )
                elif "HF_TOKEN" in msg:
                    payload["setup_hint"] = (
                        "Add HF_TOKEN=hf_your_token to .env and restart Jupiter Studio (0 MB local VRAM)."
                    )
                else:
                    payload["setup_hint"] = (
                        "Add GEMINI_API_KEY=your_key to .env and restart Jupiter Studio (0 MB local VRAM)."
                    )
            self._send_json(payload, status=503 if missing else 502)

    _BLOCKED_UPLOAD_NAMES = {
        ".env",
        ".env.local",
        ".env.development",
        ".env.production",
        ".env.staging",
        ".env.test",
        "credentials.json",
        "secrets.json",
        "token.json",
        "id_rsa",
        "id_ed25519",
        "id_ecdsa",
        "id_dsa",
        ".npmrc",
        ".netrc",
        ".pypirc",
        ".htpasswd",
    }
    _BLOCKED_UPLOAD_EXTS = (".pem", ".key", ".p12", ".pfx", ".jks", ".keystore", ".kdbx")

    @classmethod
    def _is_sensitive_filename(cls, name: str) -> bool:
        raw = str(name or "")
        if "\x00" in raw:
            return True
        normalized = raw.replace("\\", "/")
        parts = [p.strip().rstrip(". ").lower() for p in normalized.split("/") if p.strip()]
        if ".git" in parts:
            return True
        base = parts[-1] if parts else ""
        if not base:
            return False
        return (
            base in cls._BLOCKED_UPLOAD_NAMES
            or base.endswith(".env")
            or (base.startswith(".env.") and base != ".env.example")
            or base.endswith(cls._BLOCKED_UPLOAD_EXTS)
        )

    @staticmethod
    def _format_uploaded_files(
        uploaded_files: Any,
        max_chars_per_file: int = 40000,
        max_total_chars: int = 120000,
        max_files: int = 25,
    ) -> str:
        """Format browser-uploaded text/code files into safe fenced Markdown context blocks."""
        if not isinstance(uploaded_files, list) or not uploaded_files:
            return ""
        blocks: List[str] = []
        used_chars = 0
        included_count = 0
        omitted_count = 0
        for item in uploaded_files:
            if not isinstance(item, dict):
                continue
            raw_name = str(item.get("name") or "uploaded_file.txt")
            if JupiterStudioHandler._is_sensitive_filename(raw_name):
                continue
            name = re.sub(r"[\r\n\x00]+", " ", raw_name).strip() or "uploaded_file.txt"
            remaining = max_total_chars - used_chars
            if included_count >= max_files or remaining <= 0:
                omitted_count += 1
                continue
            raw_content = str(item.get("content") or "")
            cap = min(max_chars_per_file, remaining)
            snippet = raw_content[:cap]
            truncated = len(raw_content) > cap
            suffix = "\n... [truncated]" if truncated else ""
            body_text = f"{snippet}{suffix}"
            fence = _make_markdown_fence(body_text)
            blocks.append(f"#### {name}\n{fence}\n{body_text}\n{fence}")
            used_chars += len(snippet)
            included_count += 1
        if omitted_count > 0:
            blocks.append(f"*({omitted_count} additional uploaded file(s) omitted: context limit reached)*")
        return "\n\n".join(blocks)

    def _build_effective_prompt(
        self,
        prompt: str,
        uploaded_files: Any,
        workspace_files: Any,
    ) -> str:
        effective_prompt = str(prompt or "")
        try:
            vault = _get_memory_vault()
            recalled = vault.recall(effective_prompt, limit=3) if effective_prompt.strip() else []
            if recalled:
                mem_lines = [f"- [{m['topic']}] {m['content']}" for m in recalled if m.get("content")]
                if mem_lines:
                    effective_prompt = (
                        f"{effective_prompt}\n\n---\n### Persistent Workspace Memory Vault:\n"
                        + "\n".join(mem_lines)
                    )
        except Exception:
            pass
        if isinstance(uploaded_files, list) and uploaded_files:
            formatted_uploads = self._format_uploaded_files(uploaded_files)
            if formatted_uploads:
                effective_prompt = (
                    f"{effective_prompt}\n\n---\n### Uploaded User Files:\n{formatted_uploads}"
                )
        if isinstance(workspace_files, list) and workspace_files:
            pack = pack_workspace_context(REPO_ROOT, selected_files=workspace_files, include_git=True)
            if pack.get("bundle_text"):
                effective_prompt = (
                    f"{effective_prompt}\n\n---\n### Attached Project Workspace Context:\n{pack['bundle_text']}"
                )
        elif effective_prompt.strip():
            try:
                bridge = _get_local_context_bridge()
                rag = bridge.query(prompt, top_k=3)
                strong_hits = [h for h in rag.get("results", []) if float(h.get("score", 0.0)) >= 0.55]
                if strong_hits:
                    trace = rag.get("glass_box_trace", {})
                    ctx_blocks = []
                    for h in strong_hits:
                        rel_src = Path(h["source"]).name
                        fence = _make_markdown_fence(h["content"])
                        ctx_blocks.append(
                            f"#### {rel_src} (chunk {h['chunk_index']}, score={h['score']})\n{fence}\n{h['content']}\n{fence}"
                        )
                    trace_line = (
                        f"> Glass Box Trace: sources={len(strong_hits)} | "
                        f"retrieval_ms={trace.get('retrieval_time_ms', 0)}ms | vram_mb=0.0"
                    )
                    effective_prompt = (
                        f"{effective_prompt}\n\n---\n### Local Workspace Knowledge (CPU Bridge):\n"
                        f"{trace_line}\n\n" + "\n\n".join(ctx_blocks)
                    )
            except Exception:
                pass
        return effective_prompt

    def _handle_chat_stream(self, body: Dict[str, Any]) -> None:
        prompt = str(body.get("prompt") or "")
        target = str(body.get("target") or "auto:d3")
        raw_sid = str(body.get("session_id") or "").strip()
        session_id = raw_sid if _SESSION_ID_RE.match(raw_sid) else None
        history = _sanitize_history(body.get("history"))
        raw_image = body.get("image_base64")
        workspace_files = body.get("workspace_files") if isinstance(body.get("workspace_files"), list) else []
        uploaded_files = body.get("uploaded_files") if isinstance(body.get("uploaded_files"), list) else []

        # Send SSE headers
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "text/event-stream; charset=utf-8")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "close")
        self._send_security_headers()
        self.end_headers()
        self.close_connection = True

        client_alive = True
        captured_chunks: List[str] = []
        captured_reasoning: List[str] = []
        active_provider_label = ""
        stream_op_id: Optional[str] = None

        def _send(event_type: str, data: Dict[str, Any]) -> bool:
            nonlocal client_alive, active_provider_label
            if event_type == "delta" and isinstance(data, dict) and data.get("delta"):
                captured_chunks.append(str(data["delta"]))
            elif event_type == "reasoning" and isinstance(data, dict) and data.get("delta"):
                captured_reasoning.append(str(data["delta"]))
            elif event_type == "start" and isinstance(data, dict) and data.get("provider"):
                active_provider_label = str(data["provider"])
            seq = _record_sse_event(stream_op_id, event_type, data)
            if not client_alive:
                return False
            try:
                id_prefix = f"id: {seq}\n" if seq else ""
                line = f"{id_prefix}event: {event_type}\ndata: {json.dumps(data)}\n\n".encode("utf-8")
                self.wfile.write(line)
                self.wfile.flush()
                return True
            except (BrokenPipeError, ConnectionResetError, OSError):
                client_alive = False
                return False

        t0 = time.perf_counter()

        try:
            image_base64 = _sanitize_image_url(raw_image) if raw_image else None
            effective_prompt = self._build_effective_prompt(prompt, uploaded_files, workspace_files)
            if not effective_prompt.strip() and not image_base64:
                _send("error", {"error": "Prompt cannot be empty"})
                return

            try:
                from src.memoryos.control_plane import OperationState
                from src.memoryos.ops_console import OperationPlan
            except ImportError:
                from memoryos.control_plane import OperationState
                from memoryos.ops_console import OperationPlan
            import uuid as _uuid

            objective_text = (prompt or effective_prompt).strip()
            req_gate = bool(body.get("require_gate", False))
            honor_drain = bool(body.get("honor_drain", False))
            cap_begun: Optional[Dict[str, Any]] = None
            try:
                gpu_s, mod_s, vlt_s, fm_inst = _collect_capsule_snapshots(objective_text or "attached-context")
                cap_begun = _get_capsule_engine().begin_run(
                    objective_text or "(attached context)",
                    frank_model=fm_inst,
                    requested_target=target,
                    prefer_local=False,
                    require_gate=req_gate,
                    honor_drain=honor_drain,
                    gpu_profile=gpu_s,
                    models_info=mod_s,
                    vault_facts=vlt_s,
                    session_id=session_id or "",
                )
                plan = cap_begun["plan"]
            except Exception:
                cap_begun = None
                if target == "auto:d3":
                    plan = _plan_studio_objective(objective_text)
                else:
                    plan = OperationPlan(
                        op_id=f"op-{_uuid.uuid4().hex[:10]}",
                        objective=objective_text[:500],
                        intent="manual_override",
                        intent_confidence=1.0,
                        primary_target=target,
                        primary_tier="manual_override",
                        rationale=f"Direct operator resource target: {target}",
                    )

            if target == "auto:d3":
                candidates = [plan.primary_target] + [c for c in plan.fallback_chain if c != plan.primary_target]
                if "studio:frank" not in candidates:
                    candidates.append("studio:frank")
            else:
                candidates = [target]

            rec_mgr = _get_recovery_manager()
            cp_ledger = _get_control_plane_ledger()
            ops_ledger = _get_ops_ledger()
            stream_op_id = plan.op_id

            if cap_begun is not None and cap_begun.get("paused"):
                pause_ms = round((time.perf_counter() - t0) * 1000, 2)
                p_status = str(cap_begun["status"])
                gate_id = str(cap_begun.get("gate_id") or "")
                m_root = str(cap_begun.get("merkle_root") or "")
                _stash_gated_chat_context(
                    plan.op_id,
                    {
                        "effective_prompt": effective_prompt,
                        "user_text": prompt or "(attached context)",
                        "history": history,
                        "uploaded_files": uploaded_files,
                        "workspace_files": workspace_files,
                        "has_image": bool(image_base64),
                        "session_id": session_id or "",
                    },
                )
                _send("ops_plan", plan.to_dict())
                _send("ledger_gate", {
                    "op_id": plan.op_id,
                    "gate_id": gate_id,
                    "status": p_status,
                    "pause_reason": cap_begun.get("pause_reason"),
                    "merkle_root": m_root,
                    "plan": plan.to_dict(),
                })
                ops_ledger.record_run(
                    plan,
                    executed_target=plan.primary_target,
                    status=p_status,
                    latency_ms=pause_ms,
                    output_preview=f"[{p_status}] Execution halted at Ledger Gate {gate_id or 'DRAIN'}. Approve in Carbon Vault or thread to execute.",
                    reasoning_trace=plan.rationale,
                    artifacts=[{"type": "capsule", "label": f"Gate {gate_id or p_status}", "detail": f"Merkle {m_root[:12]}"}],
                    model_used=plan.primary_target,
                    session_id=session_id or "",
                )
                if client_alive:
                    _send("done", {
                        "paused": True,
                        "status": p_status,
                        "gate_id": gate_id,
                        "merkle_root": m_root,
                        "latency_ms": pause_ms,
                        "model_used": plan.primary_target,
                        "session_id": session_id,
                        "op_id": plan.op_id,
                    })
                return

            rec_mgr.save_state(
                plan.op_id,
                OperationState.RUNNING,
                objective=plan.objective[:240],
                operation_name=f"dispatch:{plan.primary_target}",
            )
            cp_ledger.append({
                "event": "operation_started",
                "op_id": plan.op_id,
                "target": plan.primary_target,
                "intent": plan.intent,
            })

            if "reclaim_vram_and_ram" in plan.preflight_actions:
                try:
                    from src.memoryos.memory_keeper import reclaim_memory
                except ImportError:
                    from memoryos.memory_keeper import reclaim_memory
                reclaim_res = reclaim_memory(ollama_host=_resolve_ollama_host() or "http://127.0.0.1:11434")
                _send("reasoning", {"delta": f"[Preflight] VRAM reclaim: {reclaim_res.get('vram_freed_mb', 0)} MB freed.\n"})

            _send("ops_plan", plan.to_dict())

            resolved_attempts: List[Tuple[str, str, str, bool]] = []
            for cand in candidates:
                m_name, p_key, is_oll = self._resolve_target(cand, effective_prompt, bool(image_base64))
                resolved_attempts.append((cand, m_name, p_key, is_oll))

            executed_cand = target
            active_model = ""
            is_local_exec = False
            last_exc: Optional[Exception] = None
            stream_started = False

            for idx, (cand_target, model_name, provider_key, is_ollama) in enumerate(resolved_attempts):
                breaker = _get_circuit_breaker(provider_key)
                if cand_target != "studio:frank" and not breaker.can_execute() and idx + 1 < len(resolved_attempts):
                    _send("reasoning", {"delta": f"[CircuitBreaker OPEN] Skipping {provider_key}; failing over...\n"})
                    continue

                is_local_exec = _is_local_execution_provider(provider_key, is_ollama)
                active_provider_label = provider_key
                executed_cand = cand_target
                if not stream_started:
                    _record_target_activity(cand_target, did_offload=(not is_local_exec))
                    if not _send("start", {"model_used": model_name, "provider": provider_key, "is_local": is_local_exec}):
                        break
                    stream_started = True
                elif idx > 0:
                    _send("reasoning", {"delta": f"[Failover -> {model_name} ({provider_key})]\n"})

                try:
                    active_model = model_name
                    if cand_target == "studio:frank":
                        frank_out = _run_frank_turn(prompt or effective_prompt)
                        pred = frank_out["prediction"]
                        _send("reasoning", {"delta": f"Frank-v1 neural classification: intent={pred['intent']} confidence={pred['confidence']} latency={pred['latency_us']} us"})
                        _send("delta", {"delta": frank_out["content"]})
                    elif is_ollama:
                        self._stream_ollama(model_name, effective_prompt, history, _send, image_base64=image_base64)
                    else:
                        active_model = (
                            self._stream_cloud(
                                provider_key,
                                model_name,
                                effective_prompt,
                                history,
                                image_base64,
                                _send,
                                allow_hydra=(cand_target == "auto:d3"),
                            )
                            or model_name
                        )
                    breaker.record_success()
                    last_exc = None
                    break
                except Exception as attempt_exc:
                    breaker.record_failure()
                    last_exc = attempt_exc
                    if idx + 1 < len(resolved_attempts) and client_alive and not captured_chunks:
                        _send("reasoning", {"delta": f"[Breaker] {provider_key} failed ({attempt_exc}); trying next resource...\n"})
                        continue
                    raise attempt_exc

            if last_exc is not None:
                raise last_exc

            latency = round((time.perf_counter() - t0) * 1000, 2)
            full_reply = "".join(captured_chunks)
            full_reason = "".join(captured_reasoning)
            out_tokens_est = max(1, len(full_reply) // 4) if full_reply else 0
            _record_studio_inference(
                active_model,
                is_local_exec,
                len(effective_prompt),
                latency,
                success=True,
                tokens_out=out_tokens_est,
            )
            meta_lbl = f"{active_model} [{active_provider_label}] · {latency} ms"
            persisted_sid = _append_studio_turn(
                session_id=session_id,
                target=executed_cand,
                user_text=prompt or "(attached context)",
                assistant_text=full_reply,
                reasoning=full_reason,
                meta_label=meta_lbl,
                uploaded_files=uploaded_files,
                workspace_files=workspace_files,
                has_image=bool(image_base64),
            )
            stream_artifacts: List[Dict[str, Any]] = []
            if persisted_sid:
                stream_artifacts.append({"type": "session", "label": f"Session {persisted_sid}", "session_id": persisted_sid})
            for uf in (uploaded_files or [])[:8]:
                if isinstance(uf, dict) and uf.get("name"):
                    stream_artifacts.append({"type": "upload", "label": str(uf["name"])[:80]})
            for wf in (workspace_files or [])[:8]:
                if wf:
                    stream_artifacts.append({"type": "workspace", "label": str(wf)[:120], "path": str(wf)[:160]})
            if image_base64:
                stream_artifacts.append({"type": "image", "label": "Attached Image"})
            merkle_root = ""
            if cap_begun is not None:
                try:
                    sealed_out = _get_capsule_engine().seal_output(
                        plan.op_id,
                        executed_target=executed_cand,
                        model_used=active_model,
                        status="COMPLETE",
                        content=full_reply,
                        reasoning_trace=full_reason[:4000] or plan.rationale,
                        latency_ms=latency,
                        session_id=persisted_sid,
                    )
                    merkle_root = str(sealed_out.get("merkle_root") or "")
                    if merkle_root:
                        stream_artifacts.append({"type": "capsule", "label": f"Merkle {merkle_root[:12]}", "detail": f"Sealed Carbon Capsule {plan.op_id}"})
                except Exception:
                    merkle_root = ""
            rec_mgr.save_state(
                plan.op_id,
                OperationState.COMPLETE,
                objective=plan.objective[:240],
                operation_name=f"dispatch:{executed_cand}",
            )
            ops_ledger.record_run(
                plan,
                executed_target=executed_cand,
                status="COMPLETE",
                latency_ms=latency,
                output_preview=full_reply[:4000],
                reasoning_trace=full_reason[:4000] or plan.rationale,
                artifacts=stream_artifacts,
                model_used=active_model,
                session_id=persisted_sid,
            )
            cp_ledger.append({"event": "operation_complete", "op_id": plan.op_id, "target": executed_cand, "latency_ms": latency})
            if client_alive:
                _send("done", {
                    "latency_ms": latency,
                    "model_used": active_model,
                    "session_id": persisted_sid,
                    "op_id": plan.op_id,
                    "merkle_root": merkle_root,
                    "capsule_sealed": bool(merkle_root),
                })
        except Exception as exc:
            fail_ms = round((time.perf_counter() - t0) * 1000, 2)
            _record_studio_inference(target, False, len(prompt), fail_ms, success=False)
            persisted_err_sid = _append_studio_turn(
                session_id=session_id,
                target=target,
                user_text=prompt or "(attached context)",
                assistant_text=f"[Error: {exc}]",
                meta_label=f"ERROR · {fail_ms} ms",
                uploaded_files=uploaded_files,
                workspace_files=workspace_files,
                has_image=bool(raw_image),
            )
            try:
                from src.memoryos.control_plane import OperationState
                _get_recovery_manager().save_state(
                    f"op-{uuid.uuid4().hex[:8]}" if "plan" not in locals() else plan.op_id,
                    OperationState.FAILED,
                    objective=(prompt or "")[:240],
                    operation_name=f"dispatch:{target}",
                )
                if "plan" in locals():
                    if locals().get("cap_begun") is not None:
                        try:
                            _get_capsule_engine().seal_output(
                                plan.op_id,
                                executed_target=target,
                                model_used=active_model or target,
                                status="FAILED",
                                content=f"[Error: {exc}]",
                                reasoning_trace="".join(captured_reasoning)[:4000] or str(exc)[:600],
                                latency_ms=fail_ms,
                                session_id=persisted_err_sid or "",
                                error=str(exc),
                            )
                        except Exception:
                            pass
                    _get_ops_ledger().record_run(
                        plan,
                        executed_target=target,
                        status="FAILED",
                        latency_ms=fail_ms,
                        output_preview=f"[Error: {exc}]"[:4000],
                        reasoning_trace="".join(captured_reasoning)[:4000] or str(exc)[:600],
                        artifacts=[{"type": "session", "label": f"Session {persisted_err_sid}", "session_id": persisted_err_sid}] if persisted_err_sid else [],
                        model_used=active_model or target,
                        session_id=persisted_err_sid or "",
                    )
                    _get_control_plane_ledger().append({"event": "operation_failed", "op_id": plan.op_id, "error": str(exc)[:240]})
            except Exception:
                pass
            _send("error", {"error": str(exc), "session_id": persisted_err_sid})

    def _handle_chat_sync(self, body: Dict[str, Any]) -> None:
        prompt = str(body.get("prompt") or "")
        target = str(body.get("target") or "auto:d3")
        raw_session_id = str(body.get("session_id") or "").strip()
        session_id = raw_session_id if _SESSION_ID_RE.match(raw_session_id) else None
        history = _sanitize_history(body.get("history"))
        raw_image = body.get("image_base64")
        workspace_files = body.get("workspace_files") if isinstance(body.get("workspace_files"), list) else []
        uploaded_files = body.get("uploaded_files") if isinstance(body.get("uploaded_files"), list) else []
        req_gate = bool(body.get("require_gate", False))
        honor_drain = bool(body.get("honor_drain", False))
        t0 = time.perf_counter()

        try:
            image_base64 = _sanitize_image_url(raw_image) if raw_image else None
        except ValueError as exc:
            self._send_json({"error": str(exc)}, status=400)
            return

        effective_prompt = self._build_effective_prompt(prompt, uploaded_files, workspace_files)
        if not effective_prompt.strip() and not image_base64:
            self._send_json({"error": "Prompt cannot be empty"}, status=400)
            return

        sync_op_id = f"op-{uuid.uuid4().hex[:10]}"
        sync_begun: Optional[Dict[str, Any]] = None
        try:
            gpu_s, mod_s, vlt_s, fm_inst = _collect_capsule_snapshots(prompt or effective_prompt)
            sync_begun = _get_capsule_engine().begin_run(
                (prompt or effective_prompt).strip() or "(attached context)",
                frank_model=fm_inst,
                requested_target=target,
                prefer_local=False,
                require_gate=req_gate,
                honor_drain=honor_drain,
                gpu_profile=gpu_s,
                models_info=mod_s,
                vault_facts=vlt_s,
                op_id=sync_op_id,
                session_id=session_id or "",
            )
            sync_op_id = str(sync_begun["op_id"])
        except Exception:
            sync_begun = None

        if sync_begun is not None and sync_begun.get("paused"):
            pause_ms = round((time.perf_counter() - t0) * 1000, 2)
            p_status = str(sync_begun["status"])
            gate_id = str(sync_begun.get("gate_id") or "")
            m_root = str(sync_begun.get("merkle_root") or "")
            _stash_gated_chat_context(
                sync_op_id,
                {
                    "effective_prompt": effective_prompt,
                    "user_text": prompt or "(attached context)",
                    "history": history,
                    "uploaded_files": uploaded_files,
                    "workspace_files": workspace_files,
                    "has_image": bool(image_base64),
                    "session_id": session_id or "",
                },
            )
            self._send_json({
                "op_id": sync_op_id,
                "paused": True,
                "status": p_status,
                "gate_id": gate_id,
                "pause_reason": sync_begun.get("pause_reason"),
                "merkle_root": m_root,
                "capsule_sealed": False,
                "latency_ms": pause_ms,
                "session_id": session_id,
            })
            return

        model_name, provider_key, is_ollama = self._resolve_target(target, effective_prompt, bool(image_base64))
        is_local_exec = _is_local_execution_provider(provider_key, is_ollama)
        _record_target_activity(target, did_offload=(not is_local_exec))
        content = ""
        err = ""

        try:
            if target == "studio:frank":
                frank_out = _run_frank_turn(prompt or effective_prompt)
                content = frank_out["content"]
            elif is_ollama:
                content, err = self._call_ollama_chat(
                    model_name,
                    effective_prompt,
                    history=history,
                    image_base64=image_base64,
                )
            else:
                content, err = self._call_cloud_direct(
                    provider_key,
                    model_name,
                    effective_prompt,
                    history=history,
                    image_base64=image_base64,
                )
        except Exception as exc:
            err = str(exc)

        latency = round((time.perf_counter() - t0) * 1000, 2)
        sync_out_toks = max(1, len(content) // 4) if (not err and content) else 0
        _record_studio_inference(
            model_name,
            is_local_exec,
            len(effective_prompt),
            latency,
            success=not bool(err),
            tokens_out=sync_out_toks,
        )
        persisted_sid = session_id
        if not err and content:
            meta_lbl = f"{model_name} [{provider_key}] · {latency} ms"
            persisted_sid = _append_studio_turn(
                session_id=session_id,
                target=target,
                user_text=prompt or "(attached context)",
                assistant_text=content,
                meta_label=meta_lbl,
                uploaded_files=uploaded_files,
                workspace_files=workspace_files,
                has_image=bool(image_base64),
            )
        safe_err = re.sub(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}", r"\1[REDACTED]", err or "")
        sync_merkle = ""
        if sync_begun is not None:
            try:
                sealed_sync = _get_capsule_engine().seal_output(
                    sync_op_id,
                    executed_target=f"{provider_key}:{model_name}",
                    model_used=model_name,
                    status="FAILED" if safe_err else "COMPLETE",
                    content=content or f"[{safe_err}]",
                    reasoning_trace=f"Synchronous /api/chat routed to {provider_key}:{model_name}.",
                    latency_ms=latency,
                    session_id=persisted_sid or "",
                    error=safe_err,
                )
                sync_merkle = str(sealed_sync.get("merkle_root") or "")
            except Exception:
                sync_merkle = ""
        try:
            from src.memoryos.ops_console import OperationPlan
            sync_plan = OperationPlan(
                op_id=sync_op_id,
                objective=(prompt or effective_prompt)[:500],
                intent="sync_api_chat",
                intent_confidence=1.0,
                primary_target=target,
                primary_tier=provider_key,
                rationale=f"Synchronous /api/chat routed to {provider_key}:{model_name}.",
            )
            sync_artifacts = []
            if persisted_sid:
                sync_artifacts.append({"type": "session", "label": f"Session {persisted_sid}", "session_id": persisted_sid})
            if sync_merkle:
                sync_artifacts.append({"type": "capsule", "label": f"Merkle {sync_merkle[:12]}", "detail": f"Sealed Carbon Capsule {sync_op_id}"})
            _get_ops_ledger().record_run(
                sync_plan,
                executed_target=f"{provider_key}:{model_name}",
                status="FAILED" if safe_err else "COMPLETE",
                latency_ms=latency,
                output_preview=(content or f"[{safe_err}]")[:4000],
                reasoning_trace=sync_plan.rationale,
                artifacts=sync_artifacts,
                model_used=model_name,
                session_id=persisted_sid or "",
            )
        except Exception:
            pass
        self._send_json({
            "op_id": sync_op_id,
            "model_used": f"{provider_key}: {model_name}",
            "content": content or f"[{safe_err}]",
            "error": safe_err or None,
            "latency_ms": latency,
            "is_local": is_local_exec,
            "session_id": persisted_sid,
            "merkle_root": sync_merkle,
            "capsule_sealed": bool(sync_merkle),
        })

    def _execute_capsule_plan_body(
        self,
        objective: str,
        plan: Any,
        *,
        execute_model: bool = False,
        session_id: str = "",
        persist_session_turn: bool = False,
        chat_context: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Execute a sealed OperationPlan (live gateway or local Frank-v1) and return metrics."""
        t0 = time.perf_counter()
        prompt_for_model = str((chat_context or {}).get("effective_prompt") or objective)
        history_for_model = list((chat_context or {}).get("history") or [])
        user_text_for_turn = str((chat_context or {}).get("user_text") or objective)
        up_files = list((chat_context or {}).get("uploaded_files") or [])
        ws_files = list((chat_context or {}).get("workspace_files") or [])
        has_img = bool((chat_context or {}).get("has_image", False))

        trace_lines: List[str] = [
            f"1. Sealed plan op_id={plan.op_id} intent='{plan.intent}' ({round(plan.intent_confidence * 100, 1)}% conf)",
            f"2. Hardware guard={plan.hardware_guard} (free_vram={plan.local_vram_free_mb} MB)",
            f"3. Primary route={plan.primary_target} ({plan.primary_tier})",
        ]
        if "reclaim_vram_and_ram" in plan.preflight_actions:
            try:
                from src.memoryos.memory_keeper import reclaim_memory
            except ImportError:
                from memoryos.memory_keeper import reclaim_memory
            reclaim_res = reclaim_memory(ollama_host=_resolve_ollama_host() or "http://127.0.0.1:11434")
            trace_lines.append(f"4. Preflight VRAM reclaim freed {reclaim_res.get('vram_freed_mb', 0)} MB")

        executed_target = plan.primary_target
        model_used = executed_target
        degraded = False
        content = ""

        if execute_model and executed_target != "studio:frank":
            gw_out = self._execute_gateway_completion(
                executed_target,
                prompt_for_model,
                history_for_model,
                use_cache=False,
            )
            content = str(gw_out.get("content") or "")
            degraded = bool(gw_out.get("degraded", False))
            model_used = f"{gw_out.get('provider_key', 'gateway')}:{gw_out.get('model_name', executed_target)}"
            if degraded:
                executed_target = model_used
            trace_lines.append(
                f"4. Executed via gateway -> {model_used} (degraded={degraded}, latency={gw_out.get('latency_ms', 0)} ms)"
            )
        else:
            prompt_in = (
                prompt_for_model
                if executed_target == "studio:frank"
                else f"Carbon Capsule Dispatch ({plan.intent} -> {executed_target}): {prompt_for_model}"
            )
            frank_res = _run_frank_turn(prompt_in)
            content = str(frank_res.get("content") if isinstance(frank_res, dict) else frank_res)
            executed_target = "studio:frank"
            model_used = "Frank-v1" if plan.primary_target == "studio:frank" else f"Frank-v1 (planned: {plan.primary_target})"
            trace_lines.append("4. Executed locally on Frank-v1 (0 MB VRAM)")

        latency_ms = round((time.perf_counter() - t0) * 1000.0, 2)
        if not (execute_model and plan.primary_target != "studio:frank"):
            _record_studio_inference(
                model_used,
                True,
                len(prompt_for_model),
                latency_ms,
                success=True,
                tokens_out=max(1, len(content) // 4) if content else 0,
            )

        reasoning_trace = "\n".join(trace_lines)
        final_sid = session_id or str((chat_context or {}).get("session_id") or "")
        if persist_session_turn and content:
            final_sid = _append_studio_turn(
                session_id=final_sid or None,
                target=plan.primary_target,
                user_text=user_text_for_turn,
                assistant_text=content,
                reasoning=reasoning_trace,
                meta_label=f"{model_used} [LEDGER SEALED] · {latency_ms} ms",
                uploaded_files=up_files,
                workspace_files=ws_files,
                has_image=has_img,
            )
        return {
            "status": "COMPLETE",
            "executed_target": executed_target,
            "model_used": model_used,
            "content": content,
            "reasoning_trace": reasoning_trace,
            "latency_ms": latency_ms,
            "degraded": degraded,
            "session_id": final_sid,
        }

    def _handle_capsule_dispatch(self, body: Dict[str, Any]) -> None:
        raw_obj = body.get("objective") if "objective" in body else body.get("prompt")
        if not isinstance(raw_obj, str) or not raw_obj.strip():
            self._send_json({"ok": False, "error": "Provide a non-empty string 'objective'"}, status=400)
            return
        if "target" in body and body.get("target") is not None and not isinstance(body.get("target"), str):
            self._send_json({"ok": False, "error": "'target' must be a string"}, status=400)
            return
        if "session_id" in body and body.get("session_id") is not None and not isinstance(body.get("session_id"), str):
            self._send_json({"ok": False, "error": "'session_id' must be a string"}, status=400)
            return

        objective = raw_obj.strip()
        target = str(body.get("target") or "auto:d3").strip() or "auto:d3"

        for b_key in ("prefer_local", "require_gate", "execute_model"):
            if b_key in body and not isinstance(body.get(b_key), bool):
                self._send_json({"ok": False, "error": f"'{b_key}' must be a boolean"}, status=400)
                return

        prefer_local = bool(body.get("prefer_local", False))
        require_gate = bool(body.get("require_gate", False))
        execute_model = bool(body.get("execute_model", False))
        raw_sid = str(body.get("session_id") or "").strip()
        session_id = raw_sid if _SESSION_ID_RE.match(raw_sid) else ""

        gpu_s, mod_s, vlt_s, fm_inst = _collect_capsule_snapshots(objective)
        eng = _get_capsule_engine()
        try:
            begun = eng.begin_run(
                objective,
                frank_model=fm_inst,
                requested_target=target,
                prefer_local=prefer_local,
                require_gate=require_gate,
                honor_drain=True,
                gpu_profile=gpu_s,
                models_info=mod_s,
                vault_facts=vlt_s,
                session_id=session_id,
            )
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
            return

        plan = begun["plan"]
        if begun["paused"]:
            p_status = str(begun["status"])
            gate_id = str(begun.get("gate_id") or "")
            m_root = str(begun["merkle_root"])
            _get_ops_ledger().record_run(
                plan,
                executed_target=plan.primary_target,
                status=p_status,
                latency_ms=0.0,
                output_preview=(
                    f"[LEDGER GATE {gate_id}] Halted before model execution; awaiting operator approval in ledger."
                    if p_status == "AWAITING_GATE"
                    else "[NODE DRAIN] Checkpointed safely to SQLite WAL + ImmutableLedger; awaiting resume."
                ),
                reasoning_trace=plan.rationale,
                artifacts=[{"type": "capsule", "label": f"Merkle {m_root[:12]}", "detail": p_status}],
                model_used=plan.primary_target,
                session_id=session_id,
            )
            self._send_json({
                "ok": True,
                "paused": True,
                "pause_reason": begun["pause_reason"],
                "op_id": begun["op_id"],
                "status": p_status,
                "gate_id": gate_id,
                "merkle_root": m_root,
                "checkpoint_count": begun["checkpoint_count"],
                "plan": plan.to_dict(),
                "frank_weights_sha256": begun["frank_weights_sha256"],
            })
            return

        t_exec = time.perf_counter()
        try:
            exec_out = self._execute_capsule_plan_body(
                objective,
                plan,
                execute_model=execute_model,
                session_id=session_id,
                persist_session_turn=False,
            )
        except Exception as exc:
            fail_ms = round((time.perf_counter() - t_exec) * 1000.0, 2)
            sealed_fail = eng.seal_output(
                plan.op_id,
                executed_target=plan.primary_target,
                model_used=plan.primary_target,
                status="FAILED",
                content=f"[Error: {exc}]",
                reasoning_trace=str(exc),
                latency_ms=fail_ms,
                session_id=session_id,
                error=str(exc),
            )
            fail_root = str(sealed_fail["merkle_root"])
            _get_ops_ledger().record_run(
                plan,
                executed_target=plan.primary_target,
                status="FAILED",
                latency_ms=fail_ms,
                output_preview=f"[Error: {exc}]"[:4000],
                reasoning_trace=str(exc)[:4000],
                artifacts=[{"type": "capsule", "label": f"Merkle {fail_root[:12]}", "detail": f"Failed {plan.op_id}"}],
                model_used=plan.primary_target,
                session_id=session_id,
            )
            self._send_json(
                {
                    "ok": False,
                    "paused": False,
                    "op_id": plan.op_id,
                    "status": "FAILED",
                    "merkle_root": fail_root,
                    "checkpoint_count": sealed_fail["checkpoint_count"],
                    "error": str(exc),
                },
                status=502,
            )
            return

        sealed = eng.seal_output(
            plan.op_id,
            executed_target=exec_out["executed_target"],
            model_used=exec_out["model_used"],
            status=exec_out["status"],
            content=exec_out["content"],
            reasoning_trace=exec_out["reasoning_trace"],
            latency_ms=exec_out["latency_ms"],
            session_id=exec_out["session_id"],
            degraded=exec_out["degraded"],
        )
        m_root = str(sealed["merkle_root"])
        _get_ops_ledger().record_run(
            plan,
            executed_target=exec_out["executed_target"],
            status=exec_out["status"],
            latency_ms=exec_out["latency_ms"],
            output_preview=exec_out["content"][:4000],
            reasoning_trace=exec_out["reasoning_trace"],
            artifacts=[{"type": "capsule", "label": f"Merkle {m_root[:12]}", "detail": f"Sealed {plan.op_id}"}],
            model_used=exec_out["model_used"],
            session_id=exec_out["session_id"],
        )
        self._send_json({
            "ok": True,
            "paused": False,
            "op_id": plan.op_id,
            "status": sealed["status"],
            "merkle_root": m_root,
            "checkpoint_count": sealed["checkpoint_count"],
            "plan": plan.to_dict(),
            "executed_target": exec_out["executed_target"],
            "model_used": exec_out["model_used"],
            "content": exec_out["content"],
            "reasoning_trace": exec_out["reasoning_trace"],
            "latency_ms": exec_out["latency_ms"],
        })

    def _handle_capsule_gate_decide(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.carbon_capsule import (
                CapsuleError,
                CapsuleStateError,
                LedgerGateError,
                is_valid_op_id,
            )
        except ImportError:
            from memoryos.carbon_capsule import (
                CapsuleError,
                CapsuleStateError,
                LedgerGateError,
                is_valid_op_id,
            )

        op_id = str(body.get("op_id") or "").strip() if isinstance(body.get("op_id"), str) else ""
        if not is_valid_op_id(op_id):
            self._send_json({"ok": False, "error": "Provide a valid 'op_id'"}, status=400)
            return
        decision = str(body.get("decision") or "").strip().upper() if isinstance(body.get("decision"), str) else ""
        if decision not in ("APPROVED", "REJECTED"):
            self._send_json({"ok": False, "error": "'decision' must be 'APPROVED' or 'REJECTED'"}, status=400)
            return

        for s_key in ("gate_id", "reason", "actor"):
            if s_key in body and body.get(s_key) is not None and not isinstance(body.get(s_key), str):
                self._send_json({"ok": False, "error": f"'{s_key}' must be a string"}, status=400)
                return

        for b_key in ("auto_resume", "execute_model", "persist_session_turn"):
            if b_key in body and not isinstance(body.get(b_key), bool):
                self._send_json({"ok": False, "error": f"'{b_key}' must be a boolean"}, status=400)
                return

        gate_id = str(body.get("gate_id") or "").strip() or None
        reason = str(body.get("reason") or "")
        actor = str(body.get("actor") or "operator")
        auto_resume = bool(body.get("auto_resume", True))
        execute_model = bool(body.get("execute_model", False))
        persist_turn = bool(body.get("persist_session_turn", False))

        eng = _get_capsule_engine()
        try:
            decided = eng.decide_gate(op_id, decision, gate_id=gate_id, reason=reason, actor=actor)
        except KeyError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=404)
            return
        except LedgerGateError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=409)
            return
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)
            return

        if decision == "REJECTED":
            _pop_gated_chat_context(op_id)
            run_doc = eng.get_run(op_id)
            if run_doc and len(run_doc.get("checkpoints") or []) >= 2:
                try:
                    from src.memoryos.ops_console import OperationPlan
                    p_dict = run_doc["checkpoints"][1]["payload"]
                    p_obj = OperationPlan(
                        op_id=op_id,
                        objective=str(p_dict.get("objective") or ""),
                        intent=str(p_dict.get("intent") or "gated"),
                        intent_confidence=float(p_dict.get("intent_confidence") or 1.0),
                        primary_target=str(p_dict.get("primary_target") or ""),
                        primary_tier=str(p_dict.get("primary_tier") or ""),
                        rationale=str(p_dict.get("rationale") or ""),
                    )
                    _get_ops_ledger().record_run(
                        p_obj,
                        executed_target=p_obj.primary_target,
                        status="GATE_REJECTED",
                        latency_ms=0.0,
                        output_preview=f"[LEDGER GATE REJECTED] {reason}".strip(),
                        reasoning_trace="Operator rejected execution through ImmutableLedger.",
                        artifacts=[{"type": "capsule", "label": f"Rejected {decided['gate_id']}", "detail": f"Merkle {decided['merkle_root'][:12]}"}],
                        model_used=p_obj.primary_target,
                        session_id=str(run_doc.get("session_id") or ""),
                    )
                except Exception:
                    pass
            self._send_json({"ok": True, "resumed": False, **decided})
            return

        if not auto_resume or eng.get_drain_mode().get("draining"):
            self._send_json({
                "ok": True,
                "resumed": False,
                "note": "Approved in ImmutableLedger; awaiting explicit resume (or drain lift)",
                **decided,
            })
            return

        saved_run = eng.get_run(op_id)
        saved_sid = str(saved_run.get("session_id") or "") if saved_run else ""
        stashed_ctx = _pop_gated_chat_context(op_id)
        try:
            resumed = eng.resume_run(
                op_id,
                lambda obj, pln, s_in: self._execute_capsule_plan_body(
                    obj,
                    pln,
                    execute_model=execute_model,
                    session_id=saved_sid,
                    persist_session_turn=persist_turn or bool(stashed_ctx),
                    chat_context=stashed_ctx,
                ),
            )
            from src.memoryos.ops_console import OperationPlan
            pd = resumed["plan"]
            p_obj = OperationPlan(
                op_id=op_id,
                objective=str(pd["objective"]),
                intent=str(pd["intent"]),
                intent_confidence=float(pd["intent_confidence"]),
                primary_target=str(pd["primary_target"]),
                primary_tier=str(pd["primary_tier"]),
                fallback_chain=list(pd.get("fallback_chain") or []),
                preflight_actions=list(pd.get("preflight_actions") or []),
                hardware_guard=str(pd.get("hardware_guard") or "nominal"),
                rationale=str(pd.get("rationale") or ""),
            )
            _get_ops_ledger().record_run(
                p_obj,
                executed_target=resumed["executed_target"],
                status=resumed["status"],
                latency_ms=resumed["latency_ms"],
                output_preview=resumed["content"][:4000],
                reasoning_trace=resumed["reasoning_trace"],
                artifacts=[{"type": "capsule", "label": f"Merkle {resumed['merkle_root'][:12]}", "detail": f"Gate Approved {decided['gate_id']}"}],
                model_used=resumed["model_used"],
                session_id=resumed.get("session_id") or "",
            )
            self._send_json({"ok": True, "resumed": True, "gate_id": decided["gate_id"], **resumed})
        except (LedgerGateError, CapsuleStateError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=409)
        except CapsuleError as exc:
            self._send_json({"ok": False, "resumed": False, "status": "FAILED", "op_id": op_id, "error": str(exc)}, status=502)

    def _handle_capsule_drain(self, body: Dict[str, Any]) -> None:
        draining = body.get("draining")
        if not isinstance(draining, bool):
            self._send_json({"ok": False, "error": "Provide boolean 'draining' (true/false)"}, status=400)
            return
        for s_key in ("reason", "actor"):
            if s_key in body and body.get(s_key) is not None and not isinstance(body.get(s_key), str):
                self._send_json({"ok": False, "error": f"'{s_key}' must be a string"}, status=400)
                return
        reason = str(body.get("reason") or "")
        actor = str(body.get("actor") or "operator")
        res = _get_capsule_engine().set_drain_mode(draining, reason=reason, actor=actor)
        self._send_json({"ok": True, **res})

    def _handle_capsule_resume(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.carbon_capsule import (
                CapsuleError,
                CapsuleStateError,
                LedgerGateError,
                is_valid_op_id,
            )
            from src.memoryos.ops_console import OperationPlan
        except ImportError:
            from memoryos.carbon_capsule import (
                CapsuleError,
                CapsuleStateError,
                LedgerGateError,
                is_valid_op_id,
            )
            from memoryos.ops_console import OperationPlan

        for b_key in ("resume_all_drained", "execute_model"):
            if b_key in body and not isinstance(body.get(b_key), bool):
                self._send_json({"ok": False, "error": f"'{b_key}' must be a boolean"}, status=400)
                return

        execute_model = bool(body.get("execute_model", False))
        resume_all = bool(body.get("resume_all_drained", False))
        eng = _get_capsule_engine()

        def _resume_single(target_op_id: str) -> Dict[str, Any]:
            stashed_ctx = _pop_gated_chat_context(target_op_id)
            out = eng.resume_run(
                target_op_id,
                lambda obj, pln, s_in: self._execute_capsule_plan_body(
                    obj,
                    pln,
                    execute_model=execute_model,
                    persist_session_turn=bool(stashed_ctx),
                    chat_context=stashed_ctx,
                ),
            )
            pd = out["plan"]
            p_obj = OperationPlan(
                op_id=target_op_id,
                objective=str(pd["objective"]),
                intent=str(pd["intent"]),
                intent_confidence=float(pd["intent_confidence"]),
                primary_target=str(pd["primary_target"]),
                primary_tier=str(pd["primary_tier"]),
                fallback_chain=list(pd.get("fallback_chain") or []),
                preflight_actions=list(pd.get("preflight_actions") or []),
                hardware_guard=str(pd.get("hardware_guard") or "nominal"),
                rationale=str(pd.get("rationale") or ""),
            )
            _get_ops_ledger().record_run(
                p_obj,
                executed_target=out["executed_target"],
                status=out["status"],
                latency_ms=out["latency_ms"],
                output_preview=out["content"][:4000],
                reasoning_trace=out["reasoning_trace"],
                artifacts=[{"type": "capsule", "label": f"Merkle {out['merkle_root'][:12]}", "detail": "Resumed from sealed checkpoint"}],
                model_used=out["model_used"],
                session_id=out.get("session_id") or "",
            )
            return out

        if resume_all:
            if eng.get_drain_mode().get("draining"):
                self._send_json(
                    {"ok": False, "error": "Node is currently DRAINING; disable drain mode before resuming checkpoints"},
                    status=409,
                )
                return
            drained = eng.list_runs(status="PAUSED_DRAIN", limit=50, oldest_first=True)
            approved_waiting = eng.list_runs(status="GATE_APPROVED", limit=50, oldest_first=True)
            resumed_list: List[Dict[str, Any]] = []
            failed_list: List[Dict[str, Any]] = []
            for item in drained + approved_waiting:
                item_op_id = str(item["op_id"])
                try:
                    resumed_list.append(_resume_single(item_op_id))
                except (LedgerGateError, CapsuleStateError, CapsuleError, KeyError, ValueError) as exc:
                    failed_list.append({"op_id": item_op_id, "error": str(exc)})
            self._send_json(
                {
                    "ok": True,
                    "resumed_count": len(resumed_list),
                    "resumed": resumed_list,
                    "failed_count": len(failed_list),
                    "failed": failed_list,
                }
            )
            return

        op_id = str(body.get("op_id") or "").strip() if isinstance(body.get("op_id"), str) else ""
        if not is_valid_op_id(op_id):
            self._send_json({"ok": False, "error": "Provide a valid 'op_id' or set 'resume_all_drained': true"}, status=400)
            return
        try:
            single_out = _resume_single(op_id)
            self._send_json({"ok": True, **single_out})
        except KeyError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=404)
        except (LedgerGateError, CapsuleStateError) as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=409)
        except CapsuleError as exc:
            self._send_json({"ok": False, "status": "FAILED", "op_id": op_id, "error": str(exc)}, status=502)
        except ValueError as exc:
            self._send_json({"ok": False, "error": str(exc)}, status=400)

    def _handle_capsule_verify(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.carbon_capsule import verify_against_local_ledger, verify_proof_capsule
        except ImportError:
            from memoryos.carbon_capsule import verify_against_local_ledger, verify_proof_capsule

        if "check_local_ledger" in body and not isinstance(body.get("check_local_ledger"), bool):
            self._send_json({"ok": False, "error": "'check_local_ledger' must be a boolean"}, status=400)
            return

        check_local = bool(body.get("check_local_ledger", False))
        if "capsule" in body:
            target_cap = body.get("capsule")
        elif "schema" in body or "checkpoints" in body:
            target_cap = body
        else:
            self._send_json({"ok": False, "error": "Provide 'capsule' object (or .jproof.json payload)"}, status=400)
            return

        if check_local and isinstance(target_cap, dict):
            rep = verify_against_local_ledger(target_cap, _get_control_plane_ledger())
        else:
            rep = verify_proof_capsule(target_cap)
        self._send_json(rep)

    def _handle_trust_receipt_verify(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.trust_receipts import verify_trust_receipt
        except ImportError:
            from memoryos.trust_receipts import verify_trust_receipt

        if "check_local_ledger" in body and not isinstance(body.get("check_local_ledger"), bool):
            self._send_json({"ok": False, "error": "'check_local_ledger' must be a boolean"}, status=400)
            return

        check_local = bool(body.get("check_local_ledger", False))
        if "receipt" in body:
            target_rec = body.get("receipt")
        elif "receipt_id" in body or "schema" in body:
            target_rec = body
        else:
            self._send_json({"ok": False, "error": "Provide 'receipt' object (or .jtrust.json payload)"}, status=400)
            return

        ledger_obj = _get_control_plane_ledger() if check_local else None
        rep = verify_trust_receipt(target_rec, ledger=ledger_obj)
        self._send_json(rep)

    def _handle_trust_receipt_from_capsule(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.carbon_capsule import is_valid_op_id
            from src.memoryos.trust_receipts import render_trust_receipt_markdown
        except ImportError:
            from memoryos.carbon_capsule import is_valid_op_id
            from memoryos.trust_receipts import render_trust_receipt_markdown

        op_id = str(body.get("op_id") or "").strip()
        if not is_valid_op_id(op_id):
            self._send_json({"ok": False, "error": "Provide a valid capsule 'op_id'"}, status=400)
            return
        cap_doc = _get_capsule_engine().export_capsule(op_id)
        if cap_doc is None:
            self._send_json({"ok": False, "error": "Capsule not found", "op_id": op_id}, status=404)
            return
        receipt = _get_trust_receipt_store().mint_from_capsule(cap_doc, frank_model=_get_frank_model())
        self._send_json({
            "ok": True,
            "receipt": receipt,
            "markdown": render_trust_receipt_markdown(receipt),
        })

    def _handle_issue_fix(self, body: Dict[str, Any]) -> None:
        try:
            from src.memoryos.issue_fixer import (
                FrankIssueFixer,
                IssueFixError,
                parse_github_issue_ref,
                validate_test_command,
            )
            from src.memoryos.trust_receipts import redact_secrets
        except ImportError:
            from memoryos.issue_fixer import (
                FrankIssueFixer,
                IssueFixError,
                parse_github_issue_ref,
                validate_test_command,
            )
            from memoryos.trust_receipts import redact_secrets

        if "execute_model" in body and not isinstance(body.get("execute_model"), bool):
            self._send_json({"ok": False, "error": "'execute_model' must be a boolean"}, status=400)
            return

        raw_files = body.get("target_files")
        if raw_files is not None:
            if not isinstance(raw_files, list) or any(not isinstance(x, str) for x in raw_files):
                self._send_json({"ok": False, "error": "'target_files' must be a list of relative path strings"}, status=400)
                return

        raw_edits = body.get("file_edits")
        if raw_edits is not None:
            if not isinstance(raw_edits, list) or any(not isinstance(x, dict) for x in raw_edits):
                self._send_json({"ok": False, "error": "'file_edits' must be a list of edit objects"}, status=400)
                return

        raw_timeout = body.get("timeout_seconds", 30.0)
        if isinstance(raw_timeout, bool) or not isinstance(raw_timeout, (int, float)):
            self._send_json({"ok": False, "error": "'timeout_seconds' must be a number"}, status=400)
            return

        issue_ref = str(body.get("issue_ref") or body.get("issue_url") or "").strip()
        issue_title = str(body.get("issue_title") or body.get("title") or "").strip()
        issue_body = str(body.get("issue_body") or body.get("body") or "").strip()
        test_cmd = body.get("test_command")
        primary_target = str(body.get("primary_target") or body.get("target") or "auto:d3").strip()
        reviewer_target = str(body.get("reviewer_target") or "groq:llama-3.3-70b-versatile").strip()
        execute_model = bool(body.get("execute_model", False))

        if issue_ref:
            try:
                parse_github_issue_ref(issue_ref)
            except ValueError as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=400)
                return

        if not issue_ref and not issue_title and not issue_body:
            self._send_json(
                {"ok": False, "error": "Provide 'issue_ref' (e.g. owner/repo#42) or 'issue_title'/'issue_body'"},
                status=400,
            )
            return

        if test_cmd is not None and (
            (isinstance(test_cmd, str) and test_cmd.strip())
            or (isinstance(test_cmd, list) and len(test_cmd) > 0)
        ):
            try:
                validate_test_command(test_cmd)
            except ValueError as exc:
                self._send_json({"ok": False, "error": str(exc)}, status=400)
                return

        def _gateway_call(prompt_txt: str, target_id: str) -> Dict[str, Any]:
            gw = self._execute_gateway_completion(target_id, prompt_txt, [], use_cache=False)
            return {
                "model_used": f"{gw.get('provider_key', 'gateway')}:{gw.get('model_name', target_id)}",
                "content": str(gw.get("content") or ""),
                "error": gw.get("error"),
                "latency_ms": gw.get("latency_ms", 0.0),
            }

        cap_op_id = ""
        cap_merkle = ""
        cap_digest = ""
        cap_eng = _get_capsule_engine()
        obj_label = issue_title or issue_ref or issue_body[:120]
        try:
            gpu_s, mod_s, vlt_s, fm_inst = _collect_capsule_snapshots(obj_label)
            begun = cap_eng.begin_run(
                f"[Issue Fix] {obj_label}",
                frank_model=fm_inst,
                requested_target=primary_target,
                prefer_local=(primary_target == "studio:frank"),
                require_gate=False,
                honor_drain=False,
                gpu_profile=gpu_s,
                models_info=mod_s,
                vault_facts=vlt_s,
            )
            cap_op_id = str(begun["op_id"])
        except Exception:
            cap_op_id = ""

        cap_info_holder: Dict[str, str] = {}

        def _seal_capsule_before_receipt(summary_ctx: Dict[str, Any]) -> Dict[str, str]:
            if not cap_op_id:
                return {}
            sealed = cap_eng.seal_output(
                cap_op_id,
                executed_target=str(summary_ctx.get("selected_model") or primary_target),
                model_used=str(summary_ctx.get("selected_model") or primary_target),
                status="COMPLETE" if summary_ctx.get("ok") else "FAILED",
                content=str(summary_ctx.get("solver_summary") or obj_label),
                reasoning_trace=str(summary_ctx.get("review_notes") or "")[:2000],
                latency_ms=float(summary_ctx.get("latency_ms") or 0.0),
                error=str(summary_ctx.get("error") or ""),
            )
            m_root = str(sealed.get("merkle_root") or "")
            exp_cap = cap_eng.export_capsule(cap_op_id) or {}
            c_dig = str(exp_cap.get("capsule_digest_sha256") or "")
            cap_info_holder.update(op_id=cap_op_id, merkle_root=m_root, capsule_digest_sha256=c_dig)
            return cap_info_holder

        fixer = FrankIssueFixer(
            repo_root=REPO_ROOT,
            receipt_store=_get_trust_receipt_store(),
            frank_model=_get_frank_model(),
        )
        try:
            res = fixer.fix_issue(
                issue_ref=issue_ref,
                issue_title=issue_title,
                issue_body=issue_body,
                target_files=raw_files,
                file_edits=raw_edits,
                test_command=test_cmd,
                timeout_seconds=float(raw_timeout),
                primary_target=primary_target,
                reviewer_target=reviewer_target,
                execute_model=execute_model,
                solver_fn=_gateway_call if execute_model else None,
                reviewer_fn=_gateway_call if execute_model else None,
                capsule_op_id=cap_op_id,
                capsule_sealer=_seal_capsule_before_receipt if cap_op_id else None,
            )
        except ValueError as exc:
            self._send_json({"ok": False, "error": redact_secrets(str(exc), max_chars=400)}, status=400)
            return
        except IssueFixError as exc:
            self._send_json({"ok": False, "error": redact_secrets(str(exc), max_chars=400)}, status=400)
            return

        if cap_info_holder.get("op_id"):
            res["capsule"] = dict(cap_info_holder)

        self._send_json(res)

    def _execute_gateway_completion(
        self,
        req_model: str,
        last_prompt: str,
        history: List[Dict[str, str]],
        use_cache: bool = True,
    ) -> Dict[str, Any]:
        """Shared failover + cache + cooldown cascade for /v1/chat/completions and /v1/messages."""
        t0 = time.perf_counter()
        cache = _get_gateway_cache() if use_cache else None
        if cache is not None:
            hit = cache.get(req_model, last_prompt, history=history)
            if hit is not None:
                latency = round((time.perf_counter() - t0) * 1000, 2)
                _get_failover_log().record(
                    requested_model=req_model,
                    resolved_provider=f"{hit['provider']} (Cache)",
                    resolved_model=hit["model"],
                    degraded=False,
                    cache_hit=True,
                    latency_ms=latency,
                )
                return {
                    "content": hit["content"],
                    "provider_key": hit["provider"],
                    "model_name": hit["model"],
                    "degraded": False,
                    "cache_hit": True,
                    "failover_reason": "",
                    "latency_ms": latency,
                }

        model_name, provider_key, is_ollama = self._resolve_target(req_model, last_prompt, False, check_cooldown=True)
        content = ""
        err = ""
        degraded = False
        failover_reason = ""
        short_key = _PROVIDER_TO_SHORT.get(provider_key, "")

        try:
            if req_model == "studio:frank":
                content = _run_frank_turn(last_prompt)["content"]
            elif is_ollama:
                content, err = self._call_ollama_chat(model_name, last_prompt, history=history, image_base64=None)
            elif short_key and _get_cooldown_ring().is_cooled_down(short_key):
                err = f"{provider_key}: active HTTP 429 cooldown"
            else:
                content, err = self._call_cloud_direct(provider_key, model_name, last_prompt, history=history, image_base64=None)
        except Exception as exc:
            err = str(exc)

        # Automatic quota-exhaustion / cooldown failover -> Local Ollama -> Built-in Frank-v1 ($0.00)
        if err or not content:
            failover_reason = err or f"{provider_key} returned empty output"
            degraded = True
            ol_content, ol_err = self._call_ollama_chat("qwen2.5-coder:7b", last_prompt, history=history, image_base64=None)
            if ol_content and not ol_err:
                content = ol_content
                provider_key, model_name = "Local Ollama", "qwen2.5-coder:7b"
            else:
                content = _run_frank_turn(last_prompt)["content"]
                provider_key, model_name = "Jupiter Built-in", "Frank-v1"

        latency = round((time.perf_counter() - t0) * 1000, 2)
        if cache is not None and not degraded and content:
            try:
                cache.put(req_model, last_prompt, content, model_name, provider_key, history=history)
            except Exception:
                pass
        gw_out_toks = max(1, len(content) // 4) if content else 0
        _record_studio_inference(
            model_name,
            provider_key in {"Local Ollama", "Jupiter Built-in"},
            len(last_prompt),
            latency,
            success=True,
            tokens_out=gw_out_toks,
        )
        _get_failover_log().record(
            requested_model=req_model,
            resolved_provider=provider_key,
            resolved_model=model_name,
            degraded=degraded,
            cache_hit=False,
            failover_reason=failover_reason,
            latency_ms=latency,
        )
        return {
            "content": content,
            "provider_key": provider_key,
            "model_name": model_name,
            "degraded": degraded,
            "cache_hit": False,
            "failover_reason": failover_reason,
            "latency_ms": latency,
        }

    @staticmethod
    def _extract_gateway_prompt_and_history(
        raw_msgs: Any,
        system_prefix: str = "",
    ) -> Tuple[Optional[str], List[Dict[str, str]], Optional[str]]:
        if not isinstance(raw_msgs, list) or not raw_msgs:
            return None, [], "'messages' must be a non-empty list"
        sys_parts: List[str] = [system_prefix.strip()] if system_prefix.strip() else []
        turns: List[Dict[str, str]] = []
        for m in raw_msgs:
            if not isinstance(m, dict):
                continue
            role = str(m.get("role") or "user").strip().lower()
            raw_c = m.get("content")
            if isinstance(raw_c, list):
                txt = "\n".join(str(b.get("text") or "") for b in raw_c if isinstance(b, dict) and b.get("text"))
            else:
                txt = str(raw_c or "")
            if not txt.strip():
                continue
            if role == "system":
                sys_parts.append(txt.strip())
            elif role in {"user", "assistant"}:
                turns.append({"role": role, "content": txt})
        if not turns:
            return None, [], "No user message content provided"
        last_prompt = turns[-1]["content"]
        if sys_parts:
            last_prompt = "\n\n".join(sys_parts) + "\n\n" + last_prompt
        return last_prompt, _sanitize_history(turns[:-1]), None

    def _handle_openai_v1_chat(self, body: Dict[str, Any]) -> None:
        """OpenAI-compatible /v1/chat/completions failover gateway for CLI/IDE coding tools."""
        last_prompt, history, err_msg = self._extract_gateway_prompt_and_history(body.get("messages"))
        if err_msg or last_prompt is None:
            self._send_json({"error": {"message": err_msg or "Invalid messages", "type": "invalid_request_error"}}, status=400)
            return

        req_model = str(body.get("model") or "auto:d3").strip() or "auto:d3"
        if ":" not in req_model and req_model in {"gpt-4o", "gpt-4o-mini", "default", "auto"}:
            req_model = "auto:d3"

        use_cache = body.get("cache", True) is not False
        out = self._execute_gateway_completion(req_model, last_prompt, history, use_cache=use_cache)
        content = out["content"]
        comp_id = f"chatcmpl-{uuid.uuid4().hex[:16]}"
        created = int(time.time())
        resolved_id = f"{out['provider_key']}:{out['model_name']}"

        if bool(body.get("stream")):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-MemoryOS-Cache", "hit" if out["cache_hit"] else "miss")
            self.send_header("X-MemoryOS-Degraded", "true" if out["degraded"] else "false")
            self._send_security_headers()
            self.end_headers()
            chunk_doc = {
                "id": comp_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": resolved_id,
                "choices": [{"index": 0, "delta": {"role": "assistant", "content": content}, "finish_reason": None}],
            }
            done_doc = {
                "id": comp_id,
                "object": "chat.completion.chunk",
                "created": created,
                "model": resolved_id,
                "choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}],
            }
            self.wfile.write(f"data: {json.dumps(chunk_doc)}\n\ndata: {json.dumps(done_doc)}\n\ndata: [DONE]\n\n".encode("utf-8"))
            self.wfile.flush()
            return

        prompt_toks = max(1, len(last_prompt) // 4)
        comp_toks = max(1, len(content) // 4)
        self._send_json({
            "id": comp_id,
            "object": "chat.completion",
            "created": created,
            "model": resolved_id,
            "degraded": out["degraded"],
            "cache_hit": out["cache_hit"],
            "choices": [
                {
                    "index": 0,
                    "message": {"role": "assistant", "content": content},
                    "finish_reason": "stop",
                }
            ],
            "usage": {
                "prompt_tokens": prompt_toks,
                "completion_tokens": comp_toks,
                "total_tokens": prompt_toks + comp_toks,
            },
        })

    def _handle_anthropic_v1_messages(self, body: Dict[str, Any]) -> None:
        """Anthropic /v1/messages failover gateway compatibility endpoint."""
        raw_sys = body.get("system")
        sys_txt = ""
        if isinstance(raw_sys, str):
            sys_txt = raw_sys
        elif isinstance(raw_sys, list):
            sys_txt = "\n".join(str(b.get("text") or "") for b in raw_sys if isinstance(b, dict) and b.get("text"))
        last_prompt, history, err_msg = self._extract_gateway_prompt_and_history(body.get("messages"), system_prefix=sys_txt)
        if err_msg or last_prompt is None:
            self._send_json({"type": "error", "error": {"type": "invalid_request_error", "message": err_msg or "Invalid messages"}}, status=400)
            return

        req_model = str(body.get("model") or "auto:d3").strip() or "auto:d3"
        if ":" not in req_model:
            req_model = "auto:d3"
        use_cache = body.get("cache", True) is not False
        out = self._execute_gateway_completion(req_model, last_prompt, history, use_cache=use_cache)
        content = out["content"]
        msg_id = f"msg_{uuid.uuid4().hex[:18]}"
        resolved_id = f"{out['provider_key']}:{out['model_name']}"
        prompt_toks = max(1, len(last_prompt) // 4)
        comp_toks = max(1, len(content) // 4)

        if bool(body.get("stream")):
            self.send_response(HTTPStatus.OK)
            self.send_header("Content-Type", "text/event-stream; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("X-MemoryOS-Cache", "hit" if out["cache_hit"] else "miss")
            self.send_header("X-MemoryOS-Degraded", "true" if out["degraded"] else "false")
            self._send_security_headers()
            self.end_headers()
            ev_start = {"type": "message_start", "message": {"id": msg_id, "type": "message", "role": "assistant", "model": resolved_id, "content": [], "stop_reason": None, "usage": {"input_tokens": prompt_toks, "output_tokens": 0}}}
            ev_blk = {"type": "content_block_start", "index": 0, "content_block": {"type": "text", "text": ""}}
            ev_delta = {"type": "content_block_delta", "index": 0, "delta": {"type": "text_delta", "text": content}}
            ev_blk_stop = {"type": "content_block_stop", "index": 0}
            ev_stop = {"type": "message_stop"}
            sse = (
                f"event: message_start\ndata: {json.dumps(ev_start)}\n\n"
                f"event: content_block_start\ndata: {json.dumps(ev_blk)}\n\n"
                f"event: content_block_delta\ndata: {json.dumps(ev_delta)}\n\n"
                f"event: content_block_stop\ndata: {json.dumps(ev_blk_stop)}\n\n"
                f"event: message_stop\ndata: {json.dumps(ev_stop)}\n\n"
            )
            self.wfile.write(sse.encode("utf-8"))
            self.wfile.flush()
            return

        self._send_json({
            "id": msg_id,
            "type": "message",
            "role": "assistant",
            "model": resolved_id,
            "degraded": out["degraded"],
            "cache_hit": out["cache_hit"],
            "content": [{"type": "text", "text": content}],
            "stop_reason": "end_turn",
            "usage": {"input_tokens": prompt_toks, "output_tokens": comp_toks},
        })

    def _handle_anthropic_v1_count_tokens(self, body: Dict[str, Any]) -> None:
        """Lightweight Anthropic /v1/messages/count_tokens compatibility shim."""
        raw_sys = body.get("system")
        sys_txt = raw_sys if isinstance(raw_sys, str) else ""
        if isinstance(raw_sys, list):
            sys_txt = "\n".join(str(b.get("text") or "") for b in raw_sys if isinstance(b, dict) and b.get("text"))
        last_prompt, history, _ = self._extract_gateway_prompt_and_history(body.get("messages"), system_prefix=sys_txt)
        total_chars = len(sys_txt) + len(last_prompt or "") + sum(len(str(h.get("content") or "")) for h in (history or []))
        self._send_json({"input_tokens": max(1, total_chars // 4)})

    @staticmethod
    def _cpu_hash_embedding(text: str, dims: int = 384) -> List[float]:
        """Zero-VRAM deterministic CPU feature-hashing fallback when Ollama is offline."""
        import hashlib
        import math

        d = max(32, min(1536, int(dims or 384)))
        vec = [0.0] * d
        clean = str(text or "").lower()
        tokens = re.findall(r"[a-z0-9_]{2,}", clean)
        shingles = [clean[i : i + 3] for i in range(max(0, min(len(clean) - 2, 1200)))]
        for feat in tokens + shingles:
            digest = hashlib.blake2b(feat.encode("utf-8", errors="ignore"), digest_size=8).digest()
            idx = int.from_bytes(digest[:4], "little") % d
            sign = 1.0 if (digest[4] & 1) == 0 else -1.0
            vec[idx] += sign
        norm = math.sqrt(sum(v * v for v in vec)) or 1.0
        return [round(v / norm, 6) for v in vec]

    def _handle_openai_v1_embeddings(self, body: Dict[str, Any]) -> None:
        """OpenAI-compatible POST /v1/embeddings backed by 0 MB VRAM CPU Ollama or deterministic CPU hash."""
        raw_input = body.get("input")
        texts: List[str] = []
        if isinstance(raw_input, str):
            if raw_input.strip():
                texts = [raw_input]
        elif isinstance(raw_input, list):
            for item in raw_input[:64]:
                if isinstance(item, str) and item.strip():
                    texts.append(item)
        if not texts:
            self._send_json(
                {"error": {"message": "Provide a non-empty 'input' string or list of strings", "type": "invalid_request_error"}},
                status=400,
            )
            return

        req_model = str(body.get("model") or "nomic-embed-text").strip() or "nomic-embed-text"
        try:
            req_dims = int(body.get("dimensions") or 768)
        except Exception:
            req_dims = 768

        ollama_url = (_resolve_ollama_host() or "http://127.0.0.1:11434").rstrip("/") + "/api/embeddings"
        embed_model = "nomic-embed-text" if req_model in ("auto:d3", "text-embedding-3-small", "text-embedding-ada-002") else req_model
        vectors: List[List[float]] = []
        degraded = req_model == "frank-cpu-hash"
        used_model = embed_model
        embedder_backend = f"ollama:{embed_model}"

        if not degraded:
            for txt in texts:
                payload = json.dumps(
                    {
                        "model": embed_model,
                        "prompt": txt[:8000],
                        "options": {"num_gpu": 0, "num_thread": 4},
                    }
                ).encode("utf-8")
                req = urllib.request.Request(
                    ollama_url,
                    data=payload,
                    headers={"Content-Type": "application/json"},
                    method="POST",
                )
                try:
                    with urllib.request.urlopen(req, timeout=8) as resp:
                        res_data = json.loads(resp.read().decode("utf-8"))
                        emb = res_data.get("embedding")
                        if isinstance(emb, list) and emb:
                            vectors.append([float(x) for x in emb])
                            continue
                except Exception:
                    pass
                degraded = True
                break

        if degraded:
            clamped_dims = max(32, min(1536, req_dims))
            used_model = f"frank-cpu-hash-{clamped_dims}"
            embedder_backend = f"cpu_hash:{used_model}"
            # Re-embed the full batch in one uniform space so partial Ollama success never mixes spaces.
            vectors = [self._cpu_hash_embedding(txt, dims=clamped_dims) for txt in texts]

        actual_dims = len(vectors[0]) if vectors else 0
        total_toks = sum(max(1, len(t) // 4) for t in texts)
        resp_doc: Dict[str, Any] = {
            "object": "list",
            "data": [
                {"object": "embedding", "index": idx, "embedding": vec}
                for idx, vec in enumerate(vectors)
            ],
            "model": used_model,
            "embedder_backend": embedder_backend,
            "dims": actual_dims,
            "degraded": degraded,
            "vram_mb": 0.0,
            "usage": {"prompt_tokens": total_toks, "total_tokens": total_toks},
        }
        if degraded and req_model != "frank-cpu-hash":
            resp_doc["warning"] = (
                f"Degraded from {embed_model} to deterministic {used_model}; "
                "hash vectors are not interoperable with semantic Ollama vectors."
            )
        out_payload = json.dumps(resp_doc).encode("utf-8")
        self.send_response(HTTPStatus.OK)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(out_payload)))
        self.send_header("X-MemoryOS-Degraded", "true" if degraded else "false")
        self.send_header("X-MemoryOS-Embedder", f"{embedder_backend}|{actual_dims}")
        self._send_security_headers()
        self.end_headers()
        self._write_bytes(out_payload)

    @staticmethod
    def _classify_workload(prompt: str, has_image: bool) -> str:
        """Map prompt intent cleanly to: fast_code | architecture | large_design | cheap_bg | balanced."""
        low = str(prompt or "").lower()
        n_chars = len(low)
        if has_image or n_chars >= 6000 or any(k in low for k in ("design doc", "design document", "specification", "rfc", "prd", "large document", "screenshot", "diagram")):
            return "large_design"
        if any(k in low for k in ("architecture", "system design", "audit", "tradeoff", "distributed", "refactor plan", "threat model")):
            return "architecture"
        if any(k in low for k in ("def ", "class ", "function", "refactor", "debug", "bug", "pytest", "unittest", "typescript", "python", "script", "code", "patch", "sql", "diff")):
            return "fast_code"
        if n_chars < 140 and any(k in low for k in ("summarize", "summary", "tag", "classify", "title", "format", "triage", "short", "clean", "convert")):
            return "cheap_bg"
        try:
            pred = _get_frank_model().predict(low)
            if pred["confidence"] >= 0.62 and pred["intent"] in ("fast_code", "architecture", "large_design", "cheap_bg"):
                return str(pred["intent"])
        except Exception:
            pass
        return "balanced"

    def _resolve_target(self, target: str, prompt: str, has_image: bool, check_cooldown: bool = False) -> Tuple[str, str, bool]:
        target_str = str(target or "auto:d3").strip()
        if target_str == "studio:frank":
            return "Frank-v1", "Jupiter Studio Built-In (Frank)", False

        def _usable(short: str) -> bool:
            if not _is_provider_usable(short):
                return False
            if check_cooldown:
                try:
                    return not _get_cooldown_ring().is_cooled_down(short)
                except Exception:
                    return True
            return True

        if target_str == "auto:d3":
            status = get_cloud_provider_status()
            workload = self._classify_workload(prompt, has_image)

            if workload == "fast_code":
                if status.get("groq", {}).get("configured") and _usable("groq"):
                    return GROQ_MODEL_MAP["Qwen3.8-27B"], "Groq Cloud", False
                if status.get("cerebras", {}).get("configured") and _usable("cerebras"):
                    return CEREBRAS_MODEL_MAP["Qwen3.8-27B"], "Cerebras Cloud", False

            if workload == "architecture":
                if status["amd_tokenlab"]["configured"] and _usable("cloud"):
                    return "DeepSeek-V4.1-Flash", "AMD Token Lab", False
                if status.get("openrouter", {}).get("configured") and _usable("openrouter"):
                    return OPENROUTER_MODEL_MAP["DeepSeek-V4.1-Flash"], "OpenRouter", False

            if workload == "large_design":
                if status["amd_tokenlab"]["configured"] and _usable("cloud"):
                    return "Gemma-4-31B-IT", "AMD Token Lab", False
                if status.get("openrouter", {}).get("configured") and _usable("openrouter"):
                    return OPENROUTER_MODEL_MAP["Gemma-4-31B-IT"], "OpenRouter", False

            if workload == "cheap_bg":
                if status["amd_tokenlab"]["configured"] and _usable("cloud"):
                    return "MiniCPM5-2B", "AMD Token Lab", False
                if status.get("groq", {}).get("configured") and _usable("groq"):
                    return GROQ_MODEL_MAP["MiniCPM5-2B"], "Groq Cloud", False
                if status.get("cerebras", {}).get("configured") and _usable("cerebras"):
                    return CEREBRAS_MODEL_MAP["MiniCPM5-2B"], "Cerebras Cloud", False

            total_chars = len(prompt)
            decision = select_model_with_d3(prompt_text=prompt, has_image=has_image, context_chars=total_chars)
            selected_model = decision.get("selected_model", "Gemma-4-31B-IT")
            # Cascade across configured & usable cloud accelerators -> live local Lemonade -> Local Ollama
            if status["amd_tokenlab"]["configured"] and _usable("cloud"):
                return selected_model, "AMD Token Lab", False
            if status.get("groq", {}).get("configured") and _usable("groq"):
                return GROQ_MODEL_MAP.get(selected_model, "llama-3.3-70b-versatile"), "Groq Cloud", False
            if status.get("openrouter", {}).get("configured") and _usable("openrouter"):
                return OPENROUTER_MODEL_MAP.get(selected_model, "deepseek/deepseek-chat"), "OpenRouter", False
            if status.get("cerebras", {}).get("configured") and _usable("cerebras"):
                return CEREBRAS_MODEL_MAP.get(selected_model, "llama-3.3-70b"), "Cerebras Cloud", False
            if status["nvidia_brev"]["configured"] and _usable("nv"):
                nv_model = NVIDIA_MODEL_MAP.get(selected_model, "meta/llama-3.3-70b-instruct")
                return nv_model, "NVIDIA NIM", False
            if status["digitalocean_mi300x"]["configured"] and _usable("do"):
                do_model = DO_MODEL_MAP.get(selected_model, "meta-llama/Llama-3.3-70B-Instruct")
                return do_model, "DigitalOcean MI300X", False
            if status.get("huggingface", {}).get("configured") and _usable("hf"):
                hf_model = "Qwen/Qwen2.5-VL-72B-Instruct" if has_image else "Qwen/Qwen2.5-Coder-32B-Instruct"
                return hf_model, "Hugging Face Router", False
            if status.get("openai", {}).get("configured") and _usable("openai"):
                oai_model = "gpt-4o" if has_image else "gpt-4o-mini"
                return oai_model, "OpenAI Cloud", False
            if status.get("gemini", {}).get("configured") and _usable("gemini"):
                return GEMINI_MODEL_MAP.get(selected_model, "gemini-3.8-flash"), "Google Gemini API", False
            if status.get("mistral", {}).get("configured") and _usable("mistral"):
                return MISTRAL_MODEL_MAP.get(selected_model, "mistral-small-latest"), "Mistral Cloud", False
            _, lemon_url = _get_lemonade_credentials()
            lemon_ok, lemon_models = _probe_lemonade_endpoint(lemon_url, 0.5)
            if lemon_ok and lemon_models:
                return lemon_models[0], "Lemonade Server (Ryzen AI)", False
            return "qwen2.5-coder:7b", "Local Ollama", True

        if target_str.startswith("ollama:"):
            return target_str.split(":", 1)[1], "Local Ollama", True

        if target_str.startswith("cloud:"):
            return target_str.split(":", 1)[1], "AMD Token Lab", False

        if target_str.startswith("openai:"):
            return target_str.split(":", 1)[1], "OpenAI Cloud", False

        if target_str.startswith("gemini:"):
            return target_str.split(":", 1)[1], "Google Gemini API", False

        if target_str.startswith("groq:"):
            return target_str.split(":", 1)[1], "Groq Cloud", False

        if target_str.startswith("mistral:"):
            m_name = target_str.split(":", 1)[1].strip() or "mistral-small-latest"
            return m_name, "Mistral Cloud", False

        if target_str.startswith("openrouter:"):
            return target_str.split(":", 1)[1], "OpenRouter", False

        if target_str.startswith("cerebras:"):
            return target_str.split(":", 1)[1], "Cerebras Cloud", False

        if target_str.startswith("nv:"):
            return target_str.split(":", 1)[1], "NVIDIA NIM", False

        if target_str.startswith("do:"):
            return target_str.split(":", 1)[1], "DigitalOcean MI300X", False

        if target_str.startswith("vllm:"):
            return target_str.split(":", 1)[1], "Local vLLM (Spark)", False

        if target_str.startswith("flare:"):
            return target_str.split(":", 1)[1], "NVIDIA Flare (Spark)", False

        if target_str.startswith("lemonade:"):
            return target_str.split(":", 1)[1], "Lemonade Server (Ryzen AI)", False

        if target_str.startswith("hf:"):
            return target_str.split(":", 1)[1], "Hugging Face Router", False

        return "Gemma-4-31B-IT", "AMD Token Lab", False

    @staticmethod
    def _resolve_cloud_credentials(provider_key: str) -> Tuple[str, str, bool]:
        """Return (api_key, base_url, is_local_openai) for the given provider label."""
        if "Lemonade" in provider_key:
            api_key, base_url = _get_lemonade_credentials()
            return api_key, base_url, True
        if "Local vLLM" in provider_key:
            api_key, base_url = _get_local_vllm_credentials()
            return api_key, base_url, True
        if "Flare" in provider_key:
            api_key, base_url = _get_nvidia_flare_credentials()
            return api_key, base_url, True
        if "Groq" in provider_key:
            api_key, base_url = _get_groq_credentials()
            return api_key, base_url, False
        if "Mistral" in provider_key:
            api_key, base_url = _get_mistral_credentials()
            return api_key, base_url, False
        if "OpenAI" in provider_key:
            api_key, base_url = _get_openai_credentials()
            return api_key, base_url, False
        if "Gemini" in provider_key:
            api_key, base_url = _get_gemini_credentials()
            return api_key, base_url, False
        if "OpenRouter" in provider_key:
            api_key, base_url = _get_openrouter_credentials()
            return api_key, base_url, False
        if "Cerebras" in provider_key:
            api_key, base_url = _get_cerebras_credentials()
            return api_key, base_url, False
        if "NVIDIA" in provider_key:
            api_key, base_url = _get_nvidia_credentials()
            return api_key, base_url, False
        if "DigitalOcean" in provider_key:
            api_key, base_url = _get_do_credentials()
            return api_key, base_url, False
        if "Hugging Face" in provider_key:
            api_key, base_url = _get_huggingface_credentials()
            return api_key, base_url, False
        api_key, base_url = _get_tokenlab_credentials()
        return api_key, base_url, False

    @staticmethod
    def _has_real_api_key(api_key: str) -> bool:
        return _is_configured_key(
            api_key,
            "your-key-here",
            "tl-your-tokenlab-key-here",
            "your-token-lab-api-key-here",
            "gsk_your-groq-key-here",
            "your-groq-api-key-here",
            "your-mistral-key-here",
            "your-mistral-api-key-here",
            "sk-or-your-openrouter-key-here",
            "your-openrouter-api-key-here",
            "csk-your-cerebras-key-here",
            "your-cerebras-api-key-here",
            "nvapi-your-nvidia-api-key-here",
            "your-nvidia-api-key-here",
            "do-ai-your-model-access-key-here",
            "hf_your-token-here",
            "your-huggingface-token-here",
            "sk-your-key-here",
            "your-openai-api-key-here",
            "AIza-your-gemini-key-here",
            "your-gemini-api-key-here",
        )

    @staticmethod
    def _build_gemini_steps(
        prompt: str,
        history: Optional[List[Dict[str, str]]],
        image_base64: Optional[str],
    ) -> List[Dict[str, Any]]:
        """Build stateless May 2026 Interactions API v1 steps from sanitized history and current turn."""
        steps: List[Dict[str, Any]] = []
        for h in _sanitize_history(history):
            step_type = "user_input" if h["role"] == "user" else "model_output"
            steps.append({
                "type": step_type,
                "content": [{"type": "text", "text": h["content"]}],
            })
        current_blocks: List[Dict[str, Any]] = [{"type": "text", "text": prompt}]
        if image_base64 and isinstance(image_base64, str):
            cleaned_img = image_base64.strip()
            if cleaned_img.lower().startswith("data:") and ";base64," in cleaned_img:
                header_part, b64_part = cleaned_img.split(";base64,", 1)
                mime_type = header_part[5:].strip().lower() or "image/png"
                raw_b64 = re.sub(r"\s+", "", b64_part)
                if raw_b64:
                    current_blocks.append({"type": "image", "mime_type": mime_type, "data": raw_b64})
            elif cleaned_img.lower().startswith("https://"):
                current_blocks.append({"type": "image", "uri": cleaned_img})
        steps.append({"type": "user_input", "content": current_blocks})
        return steps

    @staticmethod
    def _format_provider_http_error(
        provider_label: str,
        http_err: urllib.error.HTTPError,
        model_name: str,
        limit: int = 400,
    ) -> RuntimeError:
        """Read and close an upstream HTTPError safely, returning a clear RuntimeError."""
        detail = ""
        try:
            detail = http_err.read().decode("utf-8", errors="replace")[:limit]
        except Exception:
            pass
        finally:
            try:
                http_err.close()
            except Exception:
                pass
        detail = re.sub(r"(Bearer\s+)[A-Za-z0-9._\-]{8,}", r"\1[REDACTED]", detail)
        if http_err.code == 429:
            return RuntimeError(f"{provider_label}: rate limited (HTTP 429). Wait a few seconds and retry.")
        if http_err.code in (401, 403):
            return RuntimeError(f"{provider_label}: API key rejected (HTTP {http_err.code}). Check .env.")
        if http_err.code == 404:
            return RuntimeError(f"{provider_label}: model '{model_name}' not found (HTTP 404).")
        return RuntimeError(f"{provider_label}: HTTP {http_err.code} {detail}".strip())

    @classmethod
    def _format_gemini_http_error(cls, http_err: urllib.error.HTTPError, model_name: str, limit: int = 400) -> RuntimeError:
        """Read and close an upstream Gemini HTTPError safely, returning a clear RuntimeError."""
        return cls._format_provider_http_error("Google Gemini API", http_err, model_name, limit=limit)

    def _stream_gemini_interactions(
        self,
        api_key: str,
        base_url: str,
        model_name: str,
        prompt: str,
        history: List[Dict[str, str]],
        image_base64: Optional[str],
        _send: Any,
        system_prompt: str = _STUDIO_SYSTEM_PROMPT,
    ) -> str:
        """Stream a turn via Google Gemini Interactions API v1 (pure stdlib urllib + SSE)."""
        url = f"{base_url.rstrip('/')}/interactions"
        headers = {
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "x-goog-api-key": api_key,
        }
        payload_obj: Dict[str, Any] = {
            "model": model_name,
            "system_instruction": system_prompt,
            "input": self._build_gemini_steps(prompt, history, image_base64),
            "stream": True,
            "store": False,
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload_obj).encode("utf-8"),
            headers=headers,
            method="POST",
        )
        try:
            resp_ctx = urllib.request.urlopen(req, timeout=120.0)
        except urllib.error.HTTPError as http_err:
            raise self._format_gemini_http_error(http_err, model_name, limit=400) from http_err
        except urllib.error.URLError as url_err:
            raise RuntimeError(f"Google Gemini API: cannot reach {base_url} ({url_err.reason}).") from url_err

        accumulated: List[str] = []
        with resp_ctx as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line or not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if not data_str:
                    continue
                if data_str == "[DONE]":
                    break
                try:
                    obj = json.loads(data_str)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                event_type = str(obj.get("event_type") or "")
                if event_type == "error" or (not event_type and obj.get("error")):
                    err_obj = obj.get("error")
                    if isinstance(err_obj, dict):
                        msg = str(err_obj.get("message") or err_obj.get("code") or err_obj)
                    else:
                        msg = str(err_obj or obj.get("message") or "Unknown error")
                    raise RuntimeError(f"Gemini API error: {msg}")
                if event_type == "step.start":
                    step = obj.get("step") or {}
                    if isinstance(step, dict) and step.get("type") == "model_output":
                        for block in step.get("content") or []:
                            if isinstance(block, dict) and block.get("type") == "text" and block.get("text"):
                                txt = str(block["text"])
                                accumulated.append(txt)
                                if _send("delta", {"delta": txt}) is False:
                                    return "".join(accumulated)
                elif event_type == "step.delta":
                    delta = obj.get("delta") or {}
                    if not isinstance(delta, dict):
                        continue
                    d_type = delta.get("type")
                    if d_type == "text":
                        txt = delta.get("text")
                        if txt:
                            txt_str = str(txt)
                            accumulated.append(txt_str)
                            if _send("delta", {"delta": txt_str}) is False:
                                return "".join(accumulated)
                    elif d_type == "thought_summary":
                        content_obj = delta.get("content")
                        thought_txt = ""
                        if isinstance(content_obj, dict):
                            thought_txt = str(content_obj.get("text") or "")
                        elif isinstance(content_obj, list):
                            thought_txt = "".join(
                                str(b.get("text") or "")
                                for b in content_obj
                                if isinstance(b, dict) and b.get("type") == "text"
                            )
                        if not thought_txt and delta.get("text"):
                            thought_txt = str(delta["text"])
                        if thought_txt:
                            if _send("reasoning", {"delta": thought_txt}) is False:
                                return "".join(accumulated)
                elif event_type in ("interaction.completed", "interaction.complete"):
                    break
        return "".join(accumulated)

    def _stream_cloud(
        self,
        provider_key: str,
        model_name: str,
        prompt: str,
        history: List[Dict[str, str]],
        image_base64: Optional[str],
        _send: Any,
        allow_hydra: bool = False,
    ) -> str:
        api_key, base_url, is_local_openai = self._resolve_cloud_credentials(provider_key)

        if not is_local_openai and not self._has_real_api_key(api_key):
            raise RuntimeError(f"{provider_key} API key not configured in .env")

        if provider_key == "Google Gemini API":
            self._stream_gemini_interactions(
                api_key,
                base_url,
                model_name,
                prompt,
                history,
                image_base64,
                _send,
                _STUDIO_SYSTEM_PROMPT,
            )
            return model_name

        # Build grounded messages with sanitized history
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": _STUDIO_SYSTEM_PROMPT}
        ]
        for h in _sanitize_history(history):
            messages.append({"role": h["role"], "content": h["content"]})

        # Append current user prompt
        if image_base64:
            user_content: List[Dict[str, Any]] = [{"type": "text", "text": prompt}]
            user_content.append({"type": "image_url", "image_url": {"url": image_base64}})
            messages.append({"role": "user", "content": user_content})
        else:
            messages.append({"role": "user", "content": prompt})

        candidate_models = [model_name]
        if "Token Lab" in provider_key:
            for fb in ("Qwen3.8-27B", "Gemma-4-31B-IT", "DeepSeek-V4.1-Flash"):
                if fb not in candidate_models:
                    candidate_models.append(fb)
        elif "Groq" in provider_key:
            for fb in ("qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"):
                if fb not in candidate_models:
                    candidate_models.append(fb)
        elif "NVIDIA" in provider_key:
            for fb in ("mistralai/mistral-large-4-1t-a52b", "nvidia/nemotron-3.5-lightning-30b-a3b"):
                if fb not in candidate_models:
                    candidate_models.append(fb)

        resp_ctx = None
        active_model = model_name
        last_exc: Optional[Exception] = None
        url = f"{base_url.rstrip('/')}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Accept": "text/event-stream",
            "User-Agent": "JupiterStudio/1.0.1",
        }
        if api_key and api_key.upper() != "EMPTY":
            headers["Authorization"] = f"Bearer {api_key}"

        for idx, cand_model in enumerate(candidate_models):
            cand_payload = json.dumps({
                "model": cand_model,
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 2048,
                "stream": True,
            }).encode("utf-8")
            req = urllib.request.Request(url, data=cand_payload, headers=headers, method="POST")
            try:
                resp_ctx = urllib.request.urlopen(req, timeout=120.0)
                active_model = cand_model
                if idx > 0:
                    if not _send("start", {"model_used": cand_model, "provider": f"{provider_key} (Auto-Failover)", "is_local": is_local_openai}):
                        resp_ctx.close()
                        return active_model
                break
            except urllib.error.HTTPError as http_err:
                detail = ""
                retry_after = None
                try:
                    if getattr(http_err, "headers", None):
                        retry_after = http_err.headers.get("Retry-After")
                    detail = http_err.read().decode("utf-8", errors="replace")[:400]
                except Exception:
                    pass
                finally:
                    try:
                        http_err.close()
                    except Exception:
                        pass
                recorded = _record_provider_runtime_error(provider_key, http_err.code, detail, retry_after=retry_after)
                is_quota = _is_quota_or_billing_detail(http_err.code, detail)
                if not is_quota and http_err.code in (404, 410, 429, 502, 503, 504) and idx + 1 < len(candidate_models):
                    time.sleep(0.2)
                    continue
                if recorded:
                    last_exc = RuntimeError(recorded)
                elif http_err.code == 429:
                    last_exc = RuntimeError(f"{provider_key}: rate limited across all models (HTTP 429). Wait a few seconds and retry.")
                elif http_err.code in (401, 403):
                    last_exc = RuntimeError(f"{provider_key}: API key rejected (HTTP {http_err.code}). Check .env.")
                elif http_err.code == 404:
                    last_exc = RuntimeError(f"{provider_key}: model '{cand_model}' not found on this provider (HTTP 404).")
                else:
                    last_exc = RuntimeError(f"{provider_key}: HTTP {http_err.code} {detail}".strip())
                break
            except urllib.error.URLError as url_err:
                last_exc = RuntimeError(
                    f"{provider_key}: cannot reach {base_url} ({url_err.reason}). Is the server running?"
                )
                break

        # Hydra Failover for auto:d3: secondary configured cloud -> live Lemonade Server -> live Ollama
        if resp_ctx is None and allow_hydra:
            cloud_stat = get_cloud_provider_status()
            hydra_targets: List[Tuple[str, str, bool]] = []
            if "AMD Token Lab" not in provider_key and cloud_stat["amd_tokenlab"]["configured"] and _is_provider_usable("cloud"):
                hydra_targets.append(("AMD Token Lab", "Qwen3.8-27B", False))
            if "Groq" not in provider_key and cloud_stat.get("groq", {}).get("configured") and _is_provider_usable("groq"):
                hydra_targets.append(("Groq Cloud", GROQ_MODEL_MAP.get(model_name, "llama-3.3-70b-versatile"), False))
            if "OpenRouter" not in provider_key and cloud_stat.get("openrouter", {}).get("configured") and _is_provider_usable("openrouter"):
                hydra_targets.append(("OpenRouter", OPENROUTER_MODEL_MAP.get(model_name, "deepseek/deepseek-chat"), False))
            if "Cerebras" not in provider_key and cloud_stat.get("cerebras", {}).get("configured") and _is_provider_usable("cerebras"):
                hydra_targets.append(("Cerebras Cloud", CEREBRAS_MODEL_MAP.get(model_name, "llama-3.3-70b"), False))
            if "NVIDIA" not in provider_key and cloud_stat["nvidia_brev"]["configured"] and _is_provider_usable("nv"):
                hydra_targets.append(("NVIDIA NIM", NVIDIA_MODEL_MAP.get(model_name, "meta/llama-3.3-70b-instruct"), False))
            if "DigitalOcean" not in provider_key and cloud_stat["digitalocean_mi300x"]["configured"] and _is_provider_usable("do"):
                hydra_targets.append(("DigitalOcean MI300X", DO_MODEL_MAP.get(model_name, "meta-llama/Llama-3.3-70B-Instruct"), False))
            if "Mistral" not in provider_key and cloud_stat.get("mistral", {}).get("configured") and _is_provider_usable("mistral"):
                hydra_targets.append(("Mistral Cloud", MISTRAL_MODEL_MAP.get(model_name, "mistral-small-latest"), False))
            _, lemon_url = _get_lemonade_credentials()
            lemon_ok, lemon_models = _probe_lemonade_endpoint(lemon_url, 0.5)
            if lemon_ok and lemon_models:
                hydra_targets.append(("Lemonade Server (Ryzen AI)", lemon_models[0], True))
            for h_prov, h_model, h_local in hydra_targets:
                h_key, h_base, _ = self._resolve_cloud_credentials(h_prov)
                h_headers = {"Content-Type": "application/json", "Accept": "text/event-stream", "User-Agent": "JupiterStudio/1.0.1"}
                if h_key and h_key.upper() != "EMPTY":
                    h_headers["Authorization"] = f"Bearer {h_key}"
                h_payload = json.dumps({"model": h_model, "messages": messages, "temperature": 0.2, "max_tokens": 2048, "stream": True}).encode("utf-8")
                try:
                    resp_ctx = urllib.request.urlopen(urllib.request.Request(f"{h_base.rstrip('/')}/chat/completions", data=h_payload, headers=h_headers, method="POST"), timeout=120.0)
                    active_model = h_model
                    if not _send("start", {"model_used": h_model, "provider": f"{h_prov} (Hydra Failover)", "is_local": h_local}):
                        resp_ctx.close()
                        return active_model
                    break
                except Exception:
                    resp_ctx = None
            if resp_ctx is None:
                o_host = _resolve_ollama_host()
                if o_host:
                    o_tags = _http_ok(f"{o_host}/api/tags", 0.5) or {}
                    o_models = [m.get("name", "") for m in o_tags.get("models", []) if isinstance(m, dict) and m.get("name")]
                    if o_models:
                        chosen_o = o_models[0]
                        if _send("start", {"model_used": chosen_o, "provider": "Local Ollama (Hydra Failover)", "is_local": True}):
                            self._stream_ollama(chosen_o, prompt, history, _send, image_base64=image_base64)
                        return chosen_o

        if resp_ctx is None:
            if last_exc is not None:
                raise last_exc
            raise RuntimeError(f"{provider_key}: no upstream response established")

        with resp_ctx as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line or not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if data_str == "[DONE]":
                    break
                try:
                    obj = json.loads(data_str)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                if obj.get("error"):
                    err_obj = obj["error"]
                    err_msg = err_obj.get("message") if isinstance(err_obj, dict) else str(err_obj)
                    raise RuntimeError(f"{provider_key}: {err_msg or err_obj}")
                choices = obj.get("choices") or []
                if choices and isinstance(choices[0], dict):
                    choice0 = choices[0]
                    delta = choice0.get("delta") or {}
                    if isinstance(delta, dict):
                        reasoning = delta.get("reasoning_content") or delta.get("reasoning")
                        if reasoning:
                            if _send("reasoning", {"delta": str(reasoning)}) is False:
                                break
                        content = delta.get("content")
                        if content:
                            if _send("delta", {"delta": str(content)}) is False:
                                break
                    if choice0.get("finish_reason"):
                        break
        return active_model

    def _stream_ollama(
        self,
        model_name: str,
        prompt: str,
        history: List[Dict[str, str]],
        _send: Any,
        image_base64: Optional[str] = None,
    ) -> None:
        install_hint = (
            "ollama create frank -f memory/models/Modelfile.frank"
            if model_name in ("frank", "frank:latest")
            else f"ollama pull {model_name}"
        )
        host = _resolve_ollama_host()
        if not host:
            raise RuntimeError(
                "Ollama is not running. Start it on Windows (open the Ollama app or run `ollama serve`), "
                f"or select `Frank-v1 (Built-In)` (`studio:frank`) to run offline without Ollama. Setup: `{install_hint}`."
            )
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": _STUDIO_SYSTEM_PROMPT},
            *_sanitize_history(history),
        ]
        user_msg: Dict[str, Any] = {"role": "user", "content": prompt}
        raw_b64 = _extract_raw_base64_image(image_base64)
        if raw_b64:
            user_msg["images"] = [raw_b64]
        messages.append(user_msg)
        payload = json.dumps({"model": model_name, "messages": messages, "stream": True}).encode("utf-8")
        req = urllib.request.Request(
            f"{host}/api/chat", data=payload, headers={"Content-Type": "application/json"}, method="POST"
        )
        try:
            resp_ctx = urllib.request.urlopen(req, timeout=180.0)
        except urllib.error.HTTPError as http_err:
            try:
                if http_err.code == 404:
                    raise RuntimeError(f"Model '{model_name}' is not installed in Ollama. Run: {install_hint}") from http_err
                raise RuntimeError(f"Ollama HTTP {http_err.code}") from http_err
            finally:
                try:
                    http_err.close()
                except Exception:
                    pass
        except urllib.error.URLError as url_err:
            raise RuntimeError(f"Ollama unreachable at {host}: {url_err.reason}") from url_err

        with resp_ctx as resp:
            for raw_line in resp:
                line = raw_line.decode("utf-8", errors="replace").strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if not isinstance(obj, dict):
                    continue
                if obj.get("error"):
                    raise RuntimeError(f"Ollama: {obj['error']}")
                msg = obj.get("message")
                if isinstance(msg, dict):
                    thinking = msg.get("thinking")
                    if thinking:
                        if _send("reasoning", {"delta": str(thinking)}) is False:
                            break
                    chunk = msg.get("content", "")
                    if chunk:
                        if _send("delta", {"delta": str(chunk)}) is False:
                            break
                if obj.get("done"):
                    break

    def _call_cloud_direct(
        self,
        provider_key: str,
        model_name: str,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        image_base64: Optional[str] = None,
    ) -> Tuple[str, str]:
        api_key, base_url, is_local_openai = self._resolve_cloud_credentials(provider_key)

        if not is_local_openai and not self._has_real_api_key(api_key):
            return "", f"{provider_key} API key not configured in .env"

        if provider_key == "Google Gemini API":
            url = f"{base_url.rstrip('/')}/interactions"
            payload = json.dumps({
                "model": model_name,
                "system_instruction": _STUDIO_SYSTEM_PROMPT,
                "input": self._build_gemini_steps(prompt, history, image_base64),
                "stream": False,
                "store": False,
            }).encode("utf-8")
            headers = {
                "Content-Type": "application/json",
                "x-goog-api-key": api_key,
                "User-Agent": "JupiterStudio/1.0",
            }
            req = urllib.request.Request(url, data=payload, headers=headers, method="POST")
            try:
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))
                text_parts: List[str] = []
                if isinstance(data, dict):
                    for step in data.get("steps") or []:
                        if isinstance(step, dict) and step.get("type") == "model_output":
                            for block in step.get("content") or []:
                                if isinstance(block, dict) and block.get("type") == "text" and block.get("text"):
                                    text_parts.append(str(block["text"]))
                content = "".join(text_parts)
                if not content:
                    return "", f"{provider_key}: empty model_output in response"
                return content, ""
            except urllib.error.HTTPError as http_err:
                return "", str(self._format_gemini_http_error(http_err, model_name, limit=300))
            except Exception as exc:
                return "", str(exc)

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": _STUDIO_SYSTEM_PROMPT},
            *_sanitize_history(history),
        ]
        if image_base64:
            messages.append({
                "role": "user",
                "content": [
                    {"type": "text", "text": prompt},
                    {"type": "image_url", "image_url": {"url": image_base64}},
                ],
            })
        else:
            messages.append({"role": "user", "content": prompt})

        url = f"{base_url.rstrip('/')}/chat/completions"
        candidate_models = [model_name]
        if "Groq" in provider_key:
            for fb in ("qwen/qwen3.8-27b", "openai/gpt-oss-120b", "openai/gpt-oss-20b"):
                if fb not in candidate_models:
                    candidate_models.append(fb)
        elif "NVIDIA" in provider_key:
            for fb in ("mistralai/mistral-large-4-1t-a52b", "nvidia/nemotron-3.5-lightning-30b-a3b"):
                if fb not in candidate_models:
                    candidate_models.append(fb)

        headers = {
            "Content-Type": "application/json",
            "User-Agent": "JupiterStudio/1.0",
        }
        if api_key and api_key.upper() != "EMPTY":
            headers["Authorization"] = f"Bearer {api_key}"

        last_err = ""
        for idx, cand_model in enumerate(candidate_models):
            payload = json.dumps({
                "model": cand_model,
                "messages": messages,
                "temperature": 0.2,
                "max_tokens": 1024,
            }).encode("utf-8")
            req = urllib.request.Request(
                url,
                data=payload,
                headers=headers,
                method="POST",
            )
            try:
                with urllib.request.urlopen(req, timeout=45.0) as resp:
                    data = json.loads(resp.read().decode("utf-8", errors="replace"))
                choices = data.get("choices") if isinstance(data, dict) else None
                if not choices or not isinstance(choices[0], dict):
                    return "", f"{provider_key}: empty choices in response"
                msg = choices[0].get("message") or {}
                content = msg.get("content")
                if not content:
                    content = msg.get("reasoning_content") or msg.get("reasoning") or ""
                return str(content), ""
            except urllib.error.HTTPError as http_err:
                detail = ""
                retry_after = None
                try:
                    if getattr(http_err, "headers", None):
                        retry_after = http_err.headers.get("Retry-After")
                    detail = http_err.read().decode("utf-8", errors="replace")[:300]
                except Exception:
                    pass
                finally:
                    try:
                        http_err.close()
                    except Exception:
                        pass
                if http_err.code in (404, 410) and idx + 1 < len(candidate_models):
                    continue
                recorded = _record_provider_runtime_error(provider_key, http_err.code, detail, retry_after=retry_after)
                last_err = recorded or f"{provider_key}: HTTP {http_err.code} {detail}".strip()
                break
            except Exception as exc:
                return "", str(exc)
        return "", last_err

    def _call_ollama_chat(
        self,
        model: str,
        prompt: str,
        history: Optional[List[Dict[str, str]]] = None,
        image_base64: Optional[str] = None,
    ) -> Tuple[str, str]:
        host = _resolve_ollama_host() or OLLAMA_HOST.rstrip("/")
        url = f"{host}/api/chat"
        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": _STUDIO_SYSTEM_PROMPT},
            *_sanitize_history(history),
        ]
        user_msg: Dict[str, Any] = {"role": "user", "content": prompt}
        raw_b64 = _extract_raw_base64_image(image_base64)
        if raw_b64:
            user_msg["images"] = [raw_b64]
        messages.append(user_msg)
        payload = json.dumps({"model": model, "messages": messages, "stream": False}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=45) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
            if isinstance(data, dict):
                if data.get("error"):
                    return "", f"Ollama: {data['error']}"
                msg = data.get("message")
                if isinstance(msg, dict):
                    return str(msg.get("content") or msg.get("thinking") or ""), ""
                if "response" in data:
                    return str(data.get("response", "")), ""
            return "", "Ollama returned an unexpected response payload"
        except urllib.error.HTTPError as http_err:
            try:
                http_err.close()
            except Exception:
                pass
            return "", f"Ollama HTTP {http_err.code} (ensure Ollama is running on {host})"
        except Exception as exc:
            return "", f"Ollama call failed ({exc}); ensure Ollama is running on {host}"

    def _call_ollama(self, model: str, prompt: str) -> str:
        content, err = self._call_ollama_chat(model, prompt)
        return content if not err else f"[Ollama Call Failed]: {err}"


def main():
    global REPO_ROOT

    parser = argparse.ArgumentParser(description="Jupiter Studio // MemoryOS Hybrid AI Workstation")
    parser.add_argument("--host", default=os.getenv("JUPITER_STUDIO_HOST", "127.0.0.1"))
    parser.add_argument("--port", type=int, default=_safe_int_env("JUPITER_STUDIO_PORT", PORT))
    parser.add_argument("--workspace", default=None, help="Project folder to expose in Workspace Context Files")
    parser.add_argument(
        "--no-browser",
        action="store_true",
        default=os.getenv("JUPITER_NO_BROWSER", "").strip().lower() in ("1", "true", "yes"),
        help="Do not automatically open the web browser on startup",
    )
    parser.add_argument(
        "--unsafe-lan",
        action="store_true",
        default=os.getenv("JUPITER_STUDIO_UNSAFE_LAN", "").strip().lower() in ("1", "true", "yes"),
        help="Allow binding to a non-loopback address (e.g. 0.0.0.0). Always requires an access token. "
        "Traffic is plain HTTP, so only use on a trusted network.",
    )
    parser.add_argument(
        "--require-token",
        action="store_true",
        default=os.getenv("JUPITER_STUDIO_REQUIRE_TOKEN", "").strip().lower() in ("1", "true", "yes"),
        help="Require a per-launch access token even on loopback (blocks other local processes).",
    )
    parser.add_argument(
        "--acp",
        action="store_true",
        help="Run Agent Client Protocol (JSON-RPC 2.0 over stdio) server for Zed & JetBrains IDEs.",
    )
    args = parser.parse_args()

    if args.acp:
        try:
            from src.memoryos.acp_stdio import main as acp_main
        except ImportError:
            from memoryos.acp_stdio import main as acp_main
        acp_cwd = Path(args.workspace).expanduser().resolve() if args.workspace else REPO_ROOT
        if not acp_cwd.is_dir():
            acp_cwd = REPO_ROOT
        sys.exit(acp_main(["--cwd", str(acp_cwd)]))

    if not (1 <= args.port <= 65535):
        raise ValueError(f"Invalid port {args.port}: expected 1..65535")

    bind_error = _bind_host_error(args.host, args.unsafe_lan)
    if bind_error:
        print(f"[!] {bind_error}", file=sys.stderr)
        sys.exit(2)

    access_token: Optional[str] = None
    if args.require_token or not _is_loopback_bind_host(args.host):
        access_token = os.getenv("JUPITER_STUDIO_TOKEN", "").strip() or secrets.token_urlsafe(24)
        if not _ACCESS_TOKEN_RE.match(access_token):
            print("[!] JUPITER_STUDIO_TOKEN must be 16-128 chars of [A-Za-z0-9_-]", file=sys.stderr)
            sys.exit(2)

    if args.workspace:
        ws_path = Path(args.workspace).expanduser().resolve()
        if ws_path.is_dir():
            REPO_ROOT = ws_path
        else:
            print(f"[!] Warning: workspace directory not found: {ws_path}; using {REPO_ROOT}", file=sys.stderr)

    server = None
    bound_port = args.port
    max_port = min(65536, args.port + 10)
    for candidate_port in range(args.port, max_port):
        try:
            server = JupiterStudioHTTPServer((args.host, candidate_port), JupiterStudioHandler)
            bound_port = candidate_port
            break
        except OSError:
            continue

    if server is None:
        raise RuntimeError(f"Could not bind Jupiter Studio on ports {args.port}..{max_port - 1}")

    server.access_token = access_token
    display_host = "127.0.0.1" if args.host in ("0.0.0.0", "::", "") else args.host
    url = f"http://{display_host}:{bound_port}"
    if access_token:
        url = f"{url}/?t={access_token}"
    print(f"[+] Jupiter Studio active at {url}")
    if not _is_loopback_bind_host(args.host):
        print(
            f"[!] UNSAFE LAN MODE: listening on {args.host or 'all interfaces'}:{bound_port} over plain HTTP. "
            "Anyone with the token URL above can use your API keys.",
            file=sys.stderr,
        )
    print(f"[+] Workspace root: {REPO_ROOT}")

    try:
        recovered = _get_recovery_manager().recover_incomplete(ledger=_get_control_plane_ledger())
        if recovered:
            print(f"[+] RecoveryEngine: {len(recovered)} interrupted operation(s) queued for operator review")
    except Exception:
        pass

    threading.Thread(target=_probe_configured_cloud_credits, kwargs={"timeout": 4.5}, daemon=True).start()

    if IS_FROZEN and not args.no_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[*] Stopped")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
