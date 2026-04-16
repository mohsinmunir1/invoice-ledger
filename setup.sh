#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "==> Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

echo "==> Installing Python dependencies..."
pip install -q -r requirements.txt

echo "==> Generating seed data..."
cd data && python generate_seeds.py

echo "==> Running dbt pipeline..."
dbt seed --profiles-dir . --full-refresh
dbt run --profiles-dir .
dbt test --profiles-dir .
cd ..

echo "==> Installing frontend dependencies..."
cd frontend && npm install
cd ..

echo ""
echo "Setup complete. Start the services:"
echo "  make api   — FastAPI on http://localhost:8001"
echo "  make ui    — React dev server on http://localhost:5173"
