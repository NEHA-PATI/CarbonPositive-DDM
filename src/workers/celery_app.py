# src/workers/celery_app.py
from celery import Celery
import os

CELERY_BROKER = os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0")
CELERY_BACKEND = os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")

# create Celery app and expose name 'app' — Celery CLI expects 'app' by default
app = Celery("carbonpositive_workers", broker=CELERY_BROKER, backend=CELERY_BACKEND)

# (Optional) route configuration
app.conf.task_routes = {"workers.tasks.*": {"queue": "default"}}
app.conf.task_serializer = "json"
app.conf.result_serializer = "json"
app.conf.accept_content = ["json"]
