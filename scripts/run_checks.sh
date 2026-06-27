#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

if [ ! -d ".venv" ]; then
  python3 -m venv .venv
fi

. .venv/bin/activate

python -m pip install --upgrade pip setuptools wheel
pip install -e ".[dev]"

echo "== Ruff =="
ruff check .

echo "== Black =="
black --check .

echo "== Mypy =="
mypy

echo "== Pytest =="
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest -q --maxfail=1 --disable-warnings --cov --cov-fail-under=96

echo "All checks passed."
