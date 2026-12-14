#!/bin/zsh
cd "$(dirname "$0")" || exit 1
if curl -fsS http://127.0.0.1:8510/_stcore/health >/dev/null 2>&1; then
  open http://127.0.0.1:8510
  exit 0
fi
exec .venv/bin/python -m streamlit run portfolio.py --server.address=127.0.0.1 --server.port=8510 --browser.gatherUsageStats=false --server.headless=false
