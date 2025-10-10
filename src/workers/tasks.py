# src/workers/tasks.py
from workers.celery_app import app  # 'app' from celery_app.py
import time
import json
from pathlib import Path
import os
from pymongo import MongoClient

# Read MONGO_URI from env; if absent, DB save is skipped
MONGO_URI = os.getenv("MONGO_URI", None)
if MONGO_URI:
    mongo_client = MongoClient(MONGO_URI)
    db = mongo_client["carbonpositive"]
    results_coll = db["results"]
else:
    mongo_client = None
    results_coll = None

@app.task(bind=True)
def process_asset(self, asset_id, uploader_id, species_claim, geo, upload_dir, filenames=None):
    """
    Mock processing pipeline. Replace each step with real model calls later.
    Writes result.json into upload_dir and optionally saves to MongoDB.
    """
    # 1) quick precheck
    precheck = {"pass": True, "issues": []}
    # Example check - ensure at least one image:
    if not filenames or len(filenames) == 0:
        precheck["pass"] = False
        precheck["issues"].append("no_images")

    # 2) pretend we ran detection/species/fraud/biomass
    time.sleep(1)  # simulate compute time

    result = {
        "asset_id": asset_id,
        "uploader_id": uploader_id,
        "precheck": precheck,
        "detections": [{"bbox": [0, 0, 100, 100], "confidence": 0.9}],
        "species": {"top1": species_claim or "unknown", "confidence": 0.7},
        "fraud_score": 0.05,
        "biomass_kg": 10.2,
        "carbon_tonnes_CO2e": 0.037,
        "filenames": filenames,
    }

    # save to file
    upload_path = Path(upload_dir)
    upload_path.mkdir(parents=True, exist_ok=True)
    with open(upload_path / "result.json", "w", encoding="utf8") as f:
        json.dump(result, f, indent=2)

    # also persist to MongoDB when configured
    if results_coll:
        results_coll.insert_one(result)

    return result
