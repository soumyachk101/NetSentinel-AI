import os
import time
import logging
from datetime import datetime
from typing import Optional

from fastapi import APIRouter
from fastapi.responses import JSONResponse

from configs.database import DatabaseManager
from configs.schemas import HealthResponse

logger = logging.getLogger(__name__)

router = APIRouter()

_db_manager: Optional[DatabaseManager] = None


def _get_db_manager() -> DatabaseManager:
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
        return _db_manager


def _check_redis() -> str:
    try:
        import redis
        r = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        r.ping()
        return "healthy"
    except Exception as exc:
        logger.debug("Redis health check failed: %s", exc)
        return f"unhealthy: {type(exc).__name__}"


def _check_model_loaded() -> bool:
    """Best-effort check: look for model artifacts on disk."""
    model_dir = os.getenv("MODEL_DIR", "models/")
    return os.path.isdir(model_dir) and any(
        f.endswith(".pt") for f in os.listdir(model_dir)
    )


@router.get("/api/v1/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint verifying DB, Redis, and model status."""
    db = _get_db_manager()
    db_status = db.health_check()
    redis_status = _check_redis()
    model_loaded = _check_model_loaded()

    overall = "healthy"
    if db_status.get("status") != "healthy" or "healthy" not in redis_status:
        overall = "degraded"

    return HealthResponse(
        status=overall,
        database=db_status.get("status", "unknown"),
        redis=redis_status,
        model_loaded=model_loaded,
        details={
            "db": db_status,
        },
    )


@router.get("/api/v1/ready")
async def readiness_probe():
    """Kubernetes readiness probe."""
    db = _get_db_manager()
    db_status = db.health_check()
    if db_status.get("status") != "healthy":
        return JSONResponse(status_code=503, content={"status": "not ready", "reason": "database unavailable"})
    return JSONResponse(status_code=200, content={"status": "ready", "timestamp": datetime.utcnow().isoformat()})
