#!/usr/bin/env bash
set -e
cd backend
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 &
API_PID=$!
cd ../frontend
npm run start -- --hostname 0.0.0.0 --port 3000
kill "$API_PID" 2>/dev/null || true
