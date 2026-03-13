#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")/.."

if ! command -v python3 >/dev/null 2>&1; then
  echo "python3 not found"
  exit 1
fi

echo "Creating/using venv at backend/.venv"
python3 -m venv .venv

source .venv/bin/activate

echo "Upgrading pip"
python -m pip install --upgrade pip

echo "Installing backend requirements"
pip install -r requirements.txt

echo "Installing Playwright Chromium browser"
python -m playwright install chromium

echo ""
echo "Done."
echo "Next: run ./backend/scripts/run_local_backend.sh"
