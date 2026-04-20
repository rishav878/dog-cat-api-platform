#!/bin/bash
echo "Starting FastAPI backend on http://localhost:8000 ..."
echo "API Docs: http://localhost:8000/docs"
cd "$(dirname "$0")"
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
