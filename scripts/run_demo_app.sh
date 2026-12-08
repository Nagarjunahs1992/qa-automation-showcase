#!/usr/bin/env bash
# Start the NetDash demo app on http://127.0.0.1:8000
cd "$(dirname "$0")/.." && exec python -m uvicorn demo_app.app:app --port "${PORT:-8000}"
