import os
import csv
import io
from pathlib import Path

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# ---------------------------------------------------------------------------
# App setup
# ---------------------------------------------------------------------------
app = FastAPI(title="CSV Analyzer")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# In-memory store for the last analysis result
_last_result: dict | None = None

# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

@app.get("/api/health")
def health():
    return {"status": "healthy", "message": "CSV Analyzer is running"}


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed")

    data = await file.read()
    dest = UPLOAD_DIR / "uploaded.csv"
    dest.write_bytes(data)

    return {
        "message": "CSV uploaded successfully",
        "filename": file.filename,
        "size_bytes": len(data),
    }


@app.post("/api/analyze")
def analyze():
    global _last_result

    csv_path = UPLOAD_DIR / "uploaded.csv"
    if not csv_path.exists():
        raise HTTPException(status_code=404, detail="Upload a CSV file first")

    content = csv_path.read_text(encoding="utf-8", errors="replace")
    reader = csv.reader(io.StringIO(content))

    rows = list(reader)
    if not rows:
        raise HTTPException(status_code=400, detail="CSV file is empty")

    headers = rows[0]
    data_rows = [tuple(r) for r in rows[1:] if any(c.strip() for c in r)]

    seen: set = set()
    duplicates = 0
    for row in data_rows:
        if row in seen:
            duplicates += 1
        else:
            seen.add(row)

    result = {
        "total_rows": len(data_rows),
        "total_columns": len(headers),
        "columns": headers,
        "duplicate_rows": duplicates,
        "unique_rows": len(data_rows) - duplicates,
    }

    _last_result = result
    return result


@app.get("/api/results")
def get_results():
    if _last_result is None:
        raise HTTPException(status_code=404, detail="No analysis results yet")
    return _last_result


# ---------------------------------------------------------------------------
# Serve React SPA (must be last so API routes take precedence)
# ---------------------------------------------------------------------------
FRONTEND_DIST = Path(__file__).parent / "frontend-dist"

if FRONTEND_DIST.exists():
    # Mount static assets (JS, CSS, images …)
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/favicon.svg")
    def favicon():
        return FileResponse(FRONTEND_DIST / "favicon.svg")

    # Catch-all — return index.html so React Router works
    @app.get("/{full_path:path}")
    def spa_fallback(full_path: str):
        index = FRONTEND_DIST / "index.html"
        if index.exists():
            return FileResponse(index)
        raise HTTPException(status_code=404, detail="Frontend not built yet")
