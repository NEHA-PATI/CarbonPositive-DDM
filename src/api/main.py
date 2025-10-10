# src/api/main.py
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from uuid import uuid4
import os
from pathlib import Path
from workers.tasks import process_asset  # Celery task (imported for .delay())

# Create app
app = FastAPI(title="CarbonPositive - ML API", version="0.1")

# Allow local CORS (update origins in production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # in prod restrict to frontend origin(s)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure uploads folder exists
BASE_DIR = Path(__file__).resolve().parents[2]  # ml-service/src/api -> up two -> ml-service
UPLOAD_ROOT = BASE_DIR / "uploads"
UPLOAD_ROOT.mkdir(parents=True, exist_ok=True)

@app.get("/")
def home():
    return {"status": "ok", "service": "carbonpositive-ml"}

@app.post("/api/asset/tree")
async def upload_tree(
    uploader_id: str = Form(...),
    species_claim: str = Form(None),
    lat: float = Form(...),
    lon: float = Form(...),
    files: list[UploadFile] = File(...),
):
    """
    Accept multipart form:
      - uploader_id (str)
      - species_claim (optional)
      - lat, lon (floats)
      - files (one or more images) named 'files'
    """

    asset_id = str(uuid4())
    upload_dir = UPLOAD_ROOT / asset_id
    upload_dir.mkdir(parents=True, exist_ok=True)

    saved_files = []
    for f in files:
        # security: use original filename but ensure no path traversal
        safe_name = os.path.basename(f.filename)
        dest_path = upload_dir / safe_name
        contents = await f.read()
        with open(dest_path, "wb") as fh:
            fh.write(contents)
        saved_files.append(str(dest_path))

    # enqueue Celery job (async)
    job = process_asset.delay(
        asset_id=asset_id,
        uploader_id=uploader_id,
        species_claim=species_claim,
        geo={"lat": lat, "lon": lon},
        upload_dir=str(upload_dir),
        filenames=saved_files,
    )

    return JSONResponse(
        {"status": "queued", "asset_id": asset_id, "job_id": job.id},
        status_code=202,
    )
