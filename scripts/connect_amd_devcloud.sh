#!/usr/bin/env bash
# MemoryOS // Jupiter Studio — AMD Developer Cloud (MI300X 192GB) Tunnel & vLLM Helper
# Usage:
#   ./scripts/connect_amd_devcloud.sh --check
#   ./scripts/connect_amd_devcloud.sh <DROPLET_IP> [MODEL_ID]
set -euo pipefail

VLLM_PORT="${VLLM_PORT:-8000}"
if [[ ! "${VLLM_PORT}" =~ ^[0-9]+$ ]] || (( VLLM_PORT < 1 || VLLM_PORT > 65535 )); then
  echo "[!] Invalid VLLM_PORT: ${VLLM_PORT} (expected 1..65535)" >&2
  exit 2
fi
ARG1="${1:-}"
MODEL_ID="${2:-Qwen/Qwen2.5-72B-Instruct}"
PUBKEY_PATH="${HOME}/.ssh/id_ed25519.pub"

print_setup_guide() {
  echo "Usage: $0 <DROPLET_IP> [MODEL_ID]"
  echo "       $0 --check"
  echo ""
  echo "AMD Developer Cloud Target Spec:"
  echo "  Size   : gpu-mi300x1-192gb-devcloud (192 GB HBM3 VRAM)"
  echo "  Image  : amddeveloperclou-rocm102"
  echo "  Region : atl1"
  echo ""
  echo "1. Paste your SSH public key into https://devcloud.amd.com when creating an MI300X droplet:"
  if [[ -f "${PUBKEY_PATH}" ]]; then
    echo "   $(cat "${PUBKEY_PATH}")"
  else
    echo "   (Missing ${PUBKEY_PATH} — run: ssh-keygen -t ed25519)"
  fi
  echo ""
  echo "2. On the MI300X droplet, launch vLLM (OpenAI /v1 on port ${VLLM_PORT}):"
  echo "   docker run -d --name jupiter-vllm --ipc=host --net=host \\"
  echo "     --device=/dev/kfd --device=/dev/dri \\"
  echo "     vllm/vllm-openai-rocm:latest --model ${MODEL_ID} --port ${VLLM_PORT}"
  echo ""
  echo "3. Then re-run this script with your droplet IP to wire :${VLLM_PORT} straight into Jupiter Studio:"
  echo "   ./scripts/connect_amd_devcloud.sh <DROPLET_IP> ${MODEL_ID}"
}

run_tunnel_check() {
  echo "[AMD DevCloud Check] SSH binary : $(command -v ssh || echo 'MISSING')"
  if [[ -f "${PUBKEY_PATH}" ]]; then
    echo "[AMD DevCloud Check] SSH pubkey : READY (${PUBKEY_PATH})"
  else
    echo "[AMD DevCloud Check] SSH pubkey : MISSING (${PUBKEY_PATH})"
  fi

  local probe_out=""
  if command -v python3 >/dev/null 2>&1; then
    probe_out="$(python3 - <<PY 2>/dev/null || true
import json, urllib.request
url = "http://127.0.0.1:${VLLM_PORT}/v1/models"
try:
    with urllib.request.urlopen(url, timeout=1.5) as r:
        data = json.loads(r.read().decode("utf-8", errors="replace"))
        models = [m.get("id", "") for m in data.get("data", []) if isinstance(m, dict)]
        print("CONNECTED:" + (",".join(models) if models else "ready"))
except Exception:
    print("STANDBY")
PY
)"
  fi

  if [[ "${probe_out}" == CONNECTED:* ]]; then
    echo "[AMD DevCloud Check] Local :${VLLM_PORT} : CONNECTED (models: ${probe_out#CONNECTED:})"
  else
    echo "[AMD DevCloud Check] Local :${VLLM_PORT} : STANDBY (no tunnel/vLLM listening on 127.0.0.1:${VLLM_PORT})"
  fi
  echo ""
  print_setup_guide
}

if [[ -z "${ARG1}" || "${ARG1}" == "-h" || "${ARG1}" == "--help" ]]; then
  print_setup_guide
  exit 1
fi

if [[ "${ARG1}" == "--check" || "${ARG1}" == "--status" || "${ARG1}" == "check" ]]; then
  run_tunnel_check
  exit 0
fi

DROPLET_IP="${ARG1}"
if [[ ! "${DROPLET_IP}" =~ ^[A-Za-z0-9._:-]+$ || "${DROPLET_IP}" == -* ]]; then
  echo "[!] Invalid DROPLET_IP / hostname: ${DROPLET_IP}" >&2
  exit 2
fi
if ! command -v ssh >/dev/null 2>&1; then
  echo "[!] ssh binary not found in PATH. Install OpenSSH client first." >&2
  exit 2
fi

echo "[Jupiter Studio] Tunneling AMD Developer Cloud (${DROPLET_IP}:${VLLM_PORT}) -> http://127.0.0.1:${VLLM_PORT}/v1 ..."
echo "[Jupiter Studio] Select 'Local vLLM (:${VLLM_PORT})' in http://127.0.0.1:7860 once connected."
exec ssh -N \
  -o ServerAliveInterval=30 \
  -o ServerAliveCountMax=3 \
  -o ExitOnForwardFailure=yes \
  -L "${VLLM_PORT}:127.0.0.1:${VLLM_PORT}" \
  "root@${DROPLET_IP}"
