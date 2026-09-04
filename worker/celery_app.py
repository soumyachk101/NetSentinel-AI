import os
import logging
from celery import Celery

logger = logging.getLogger(__name__)

BROKER_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
RESULT_BACKEND = os.getenv("REDIS_URL", "redis://localhost:6379/0")

app = Celery(
    "netsentinel",
    broker=BROKER_URL,
    backend=RESULT_BACKEND,
)

# Task routing
app.conf.task_routes = {
    "worker.tasks.analysis_tasks.analyze_traffic": {"queue": "analysis"},
    "worker.tasks.analysis_tasks.process_pcap": {"queue": "processing"},
    "worker.tasks.analysis_tasks.run_inference": {"queue": "inference"},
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

# Beat schedule: optional periodic model retraining check
app.conf.beat_schedule = {
    "check-model-retraining": {
    "task": "worker.tasks.analysis_tasks.run_inference",
    "schedule": 3600.0,
    "kwargs": {"features_path": None, "session_id": None},
    },
}

logger.info("Celery app configured with broker=%s", BROKER_URL)
