import os
import logging
from celery import Celery

logger = logging.getLogger(__name__)

BROKER_URL = os.getenv("REDIS_URL", os.getenv("CELERY_BROKER_URL", "redis://localhost:6379/0"))
RESULT_BACKEND = os.getenv("REDIS_URL", os.getenv("CELERY_RESULT_BACKEND", "redis://localhost:6379/0"))

app = Celery(
    "netsentinel",
    broker=BROKER_URL,
    backend=RESULT_BACKEND,
    include=["worker.tasks.analysis_tasks"],
)

# Autodiscover tasks in worker.tasks
app.autodiscover_tasks(["worker.tasks"])

# Task routing — single canonical task name
app.conf.task_routes = {
    "worker.tasks.analysis_tasks.analyze_traffic_task": {"queue": "analysis"},
}

# Serialization
app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_acks_late=True,
    task_reject_on_worker_lost=True,
    worker_prefetch_multiplier=1,
)

# Beat schedule: periodic hook referencing the canonical task signature
app.conf.beat_schedule = {
    "check-model-retraining": {
        "task": "worker.tasks.analysis_tasks.analyze_traffic_task",
        "schedule": 3600.0,
        "kwargs": {"file_path": "", "session_id": ""},
    },
}

logger.info("Celery app configured with broker=%s", BROKER_URL)
