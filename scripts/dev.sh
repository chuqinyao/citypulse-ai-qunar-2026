#!/usr/bin/env bash
set -euo pipefail

PROJECT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
if [ ! -d "$PROJECT_DIR/.venv" ]; then
  python3 -m venv "$PROJECT_DIR/.venv"
  "$PROJECT_DIR/.venv/bin/pip" install -r "$PROJECT_DIR/backend/requirements.txt"
fi
if [ ! -d "$PROJECT_DIR/frontend/node_modules" ]; then
  (cd "$PROJECT_DIR/frontend" && npm install)
fi
if [ ! -f "$PROJECT_DIR/data/demo/city_signals.csv" ]; then
  "$PROJECT_DIR/.venv/bin/python" "$PROJECT_DIR/scripts/generate_demo_data.py"
  "$PROJECT_DIR/.venv/bin/python" "$PROJECT_DIR/scripts/run_backtest.py"
fi
(cd "$PROJECT_DIR/backend" && "$PROJECT_DIR/.venv/bin/uvicorn" app.main:app --reload --port 8000) &
BACKEND_PID=$!
trap 'kill "$BACKEND_PID" 2>/dev/null || true' EXIT
(cd "$PROJECT_DIR/frontend" && npm run dev)

