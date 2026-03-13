#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if [[ ! -d ".venv" ]]; then
  echo "Missing backend/.venv. Run: ./backend/scripts/setup_local_html_overlay.sh"
  exit 1
fi

source .venv/bin/activate

# Enable HTML overlay rendering (Playwright)
export USE_HTML_OVERLAY="${USE_HTML_OVERLAY:-true}"

# Ensure local imports like `from generate_infographic import ...` work.
export PYTHONPATH="$(pwd)"

echo "Starting backend on http://localhost:7001 (USE_HTML_OVERLAY=$USE_HTML_OVERLAY)"
python app.py
