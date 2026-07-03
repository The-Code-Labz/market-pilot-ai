#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

echo "==> Installing backend deps..."
python3 -m venv backend/.venv
backend/.venv/bin/pip install -r backend/requirements.txt

echo "==> Installing frontend deps..."
cd frontend
npm install
npm run build
cd ..

echo "==> Starting backend on http://localhost:8000"
echo "==> Frontend built at ./frontend/dist"
echo "==> Serve frontend with: cd frontend && npm run preview"
backend/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --app-dir backend
