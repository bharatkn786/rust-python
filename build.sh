#!/bin/bash
# =============================================================================
# build.sh  — Build the React frontend for production
# The FastAPI backend serves the built assets from backend/frontend-dist/
# =============================================================================
set -e

REPO_ROOT="$(cd "$(dirname "$0")" && pwd)"
FRONTEND_DIR="$REPO_ROOT/frontend"

echo "=== Step 1: Build React frontend ==="
cd "$FRONTEND_DIR"
npm install
npm run build
# Output lands in backend/frontend-dist (set in vite.config.js)

echo ""
echo "=== Done! ==="
echo "To run locally:"
echo "  pip install -r backend/requirements.txt"
echo "  uvicorn backend.main:app --reload --port 8000"
echo ""
echo "Frontend dev server (with proxy):"
echo "  cd frontend && npm run dev"
