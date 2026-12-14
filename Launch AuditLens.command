#!/bin/zsh
cd "$(dirname "$0")" || exit 1
if curl -fsS http://127.0.0.1:8511/_stcore/health >/dev/null 2> /dev/null; then
  open http://127.0.0.1:8511
  exit 0
fi
exec .venv/bin/python -m streamlit run app.py --server.address=127.0.0.1 --server.port=8511 --browser.gatherUsageStats=false --server.headless=false
