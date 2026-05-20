#!/usr/bin/env bash
# Quick Phase 2 health check (run from backend/)
set -e
PY="${PY:-.venv/Scripts/python.exe}"
echo "== Django check =="
"$PY" manage.py check
echo ""
echo "== Phase 2 migrations =="
"$PY" manage.py showmigrations core payments notifications
echo ""
echo "== Site settings API (server must be running for this) =="
if curl -sf http://localhost:8000/api/v1/site-settings/ >/dev/null 2>&1; then
  echo "OK: site-settings reachable"
else
  echo "SKIP: start runserver first to test site-settings"
fi
echo ""
echo "Done."
