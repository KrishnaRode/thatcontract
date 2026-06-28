#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────
#  ThatContract — one-command launcher (macOS / Linux)
#  Checks Node + Python + Ollama, starts Ollama, sets up the
#  backend venv + frontend deps, then runs both services.
#    Backend  → http://localhost:8000  (FastAPI)
#    Frontend → http://localhost:3000  (Next.js)
# ─────────────────────────────────────────────────────────────
set -euo pipefail
cd "$(dirname "$0")"

OLLAMA_HOST_URL="${OLLAMA_HOST:-http://localhost:11434}"
BACKEND_PORT="${THATCONTRACT_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"
DEFAULT_MODEL="${MODEL:-llama3.2}"

bold() { printf "\033[1m%s\033[0m\n" "$1"; }
info() { printf "\033[36m›\033[0m %s\n" "$1"; }
ok()   { printf "\033[32m✓\033[0m %s\n" "$1"; }
err()  { printf "\033[31m✗ %s\033[0m\n" "$1" >&2; }

bold "ThatContract — Understand before you sign."
echo

# 1) Prerequisites ------------------------------------------------------------
command -v node >/dev/null 2>&1 || { err "Node.js is not installed (https://nodejs.org)"; exit 1; }
command -v npm  >/dev/null 2>&1 || { err "npm is not installed (ships with Node.js)"; exit 1; }
ok "Node.js $(node --version)"

# Prefer a 3.11–3.13 interpreter (some PDF libs lack 3.14 wheels).
PYTHON=""
for cand in python3.12 python3.11 python3.13 python3; do
  if command -v "$cand" >/dev/null 2>&1; then PYTHON="$cand"; break; fi
done
[ -n "$PYTHON" ] || { err "Python 3.11–3.13 is not installed (https://www.python.org)"; exit 1; }
ok "Python $($PYTHON --version 2>&1 | awk '{print $2}') ($PYTHON)"

command -v ollama >/dev/null 2>&1 || { err "Ollama is not installed (https://ollama.com/download)"; exit 1; }
ok "Ollama $(ollama --version 2>/dev/null | head -1)"

# 2) Ollama server ------------------------------------------------------------
if ! curl -fsS "${OLLAMA_HOST_URL}/api/tags" >/dev/null 2>&1; then
  info "Starting 'ollama serve' in the background…"
  ollama serve >/tmp/thatcontract-ollama.log 2>&1 &
  for _ in $(seq 1 30); do curl -fsS "${OLLAMA_HOST_URL}/api/tags" >/dev/null 2>&1 && break; sleep 1; done
fi
curl -fsS "${OLLAMA_HOST_URL}/api/tags" >/dev/null 2>&1 || { err "Could not reach Ollama at ${OLLAMA_HOST_URL}."; exit 1; }
ok "Ollama is running"

# Pull a default model only if NONE is installed (the app auto-detects what you have).
if [ -z "$(ollama list 2>/dev/null | awk 'NR>1 && $1!="" {print $1}')" ]; then
  info "No Ollama models found — pulling '${DEFAULT_MODEL}' (first run only)…"
  ollama pull "${DEFAULT_MODEL}"
fi
ok "An Ollama model is available"

# 3) Backend (FastAPI) --------------------------------------------------------
info "Setting up backend…"
pushd backend >/dev/null
if [ ! -d .venv ]; then
  info "Creating Python virtualenv…"
  "$PYTHON" -m venv .venv
fi
# shellcheck disable=SC1091
source .venv/bin/activate
if [ ! -f .venv/.deps-installed ] || [ requirements.txt -nt .venv/.deps-installed ]; then
  info "Installing backend dependencies…"
  pip install --quiet --upgrade pip
  pip install --quiet -r requirements.txt
  touch .venv/.deps-installed
fi
ok "Backend ready"
info "Starting backend on http://localhost:${BACKEND_PORT}…"
uvicorn app.main:app --host 127.0.0.1 --port "${BACKEND_PORT}" >/tmp/thatcontract-backend.log 2>&1 &
BACKEND_PID=$!
deactivate
popd >/dev/null

# 4) Frontend (Next.js) -------------------------------------------------------
info "Setting up frontend…"
pushd frontend >/dev/null
[ -d node_modules ] || { info "Installing frontend dependencies…"; npm install; }
ok "Frontend ready"
export NEXT_PUBLIC_API_BASE="http://localhost:${BACKEND_PORT}"
info "Starting frontend on http://localhost:${FRONTEND_PORT}…"
PORT="${FRONTEND_PORT}" npm run dev >/tmp/thatcontract-frontend.log 2>&1 &
FRONTEND_PID=$!
popd >/dev/null

# 5) Wait + clean shutdown ----------------------------------------------------
cleanup() {
  echo
  info "Shutting down…"
  kill "${BACKEND_PID}" "${FRONTEND_PID}" >/dev/null 2>&1 || true
  exit 0
}
trap cleanup INT TERM

for _ in $(seq 1 60); do curl -fsS "http://localhost:${FRONTEND_PORT}" >/dev/null 2>&1 && break; sleep 1; done
echo
bold "ThatContract is running → http://localhost:${FRONTEND_PORT}"
info "Backend API → http://localhost:${BACKEND_PORT}/api/health   (logs: /tmp/thatcontract-*.log)"
info "Press Ctrl+C to stop both services."
echo
wait
