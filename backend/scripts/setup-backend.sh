#!/usr/bin/env bash
# Run from repo root or backend/:  bash scripts/setup-backend.sh
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
PY=".venv/Scripts/python.exe"

echo "==> migrate"
"$PY" manage.py migrate

echo "==> seed Warri demo data"
"$PY" manage.py seed_warri

echo ""
echo "Done. Demo logins:"
echo "  Admin:    08000000001 / admin12345"
echo "  Customer: 08000000002 / customer123"
echo "  Rider:    08000000003 / rider12345"
echo "  Vendors:  08012345001+ / vendor12345"
echo ""
echo "Start API: $PY manage.py runserver"
