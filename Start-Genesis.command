#!/bin/bash
set -eu
cd "$(dirname "$0")"
if [ ! -x .venv/bin/python ]; then
  if command -v python3.12 >/dev/null; then python3.12 -m venv .venv; else python3 -m venv .venv; fi
fi
if [ ! -f .venv/.voice-ready ]; then
  .venv/bin/python -m pip install -r requirements-voice.txt
  .venv/bin/python -m scripts.setup_voice
  touch .venv/.voice-ready
fi
echo 'Open http://127.0.0.1:8090/#contact in Chrome or Safari. Press Control+C to stop.'
exec .venv/bin/python -m uvicorn showcase.server:app --host 127.0.0.1 --port 8090
