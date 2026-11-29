#!/bin/bash
# =============================================================================
# Databricks Apps startup script
# Starts the FastAPI server (which also serves the React frontend).
# Databricks injects $PORT automatically.
# =============================================================================
set -e

echo "=== CSV Analyzer startup ==="
echo "PORT: ${PORT:-8000}"

# Move to the repository root directory
cd "$(dirname "$0")"

# Install Python dependencies from the backend folder
pip install -r backend/requirements.txt --quiet

# Ensure uploads directory exists inside backend
mkdir -p backend/uploads

# Launch FastAPI from the root pointing to backend.main
exec uvicorn backend.main:app --host 0.0.0.0 --port "${PORT:-8000}"
