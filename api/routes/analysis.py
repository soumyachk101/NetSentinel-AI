import os
import uuid
import logging
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from fastapi.responses import JSONResponse

from configs.schemas import (
    AnalysisRequest,
    PredictionResponse,
    PredictionItem,
    TopFeature,
    SessionStatus,
    ErrorResponse,
)
from configs.database import DatabaseManager
from configs.models import Session, Prediction

logger = logging.getLogger(__name__)

router = APIRouter()

# Upload config
MAX_UPLOAD_SIZE_MB = int(os.getenv("MAX_UPLOAD_SIZE_MB", "500"))
MAX_UPLOAD_SIZE_BYTES = MAX_UPLOAD_SIZE_MB * 1024 * 1024
ALLOWED_EXTENSIONS = {".pcap", ".pcapng", ".csv", ".cap"}
UPLOAD_DIR = os.getenv("UPLOAD_DIR", "uploads/raw/")

_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
    global _db_manager
    if _db_manager is None:
        _db_manager = DatabaseManager()
    return _db_manager


def _validate_upload(file: UploadFile) -> None:
    """Validate file extension and size."""
    filename = file.filename or ""
    _, ext = os.path.splitext(filename)
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}",
        )


async def _read_upload_size(file: UploadFile) -> int:
    """Return size in bytes of an uploaded file."""
    content = await file.read()
    await file.seek(0)
    return len(content)


@router.post("/analyze", response_model=dict, status_code=status.HTTP_202_ACCEPTED)
async def analyze_traffic(file: UploadFile = File(...)):
    """
    Upload a PCAP/CSV file for analysis.
    Validates format/size, creates a session, queues a Celery task,
    and returns the session_id and status.
    """
    _validate_upload(file)
    size = await _read_upload_size(file)
    if size > MAX_UPLOAD_SIZE_BYTES:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File exceeds maximum size of {MAX_UPLOAD_SIZE_MB}MB",
        )

    session_id = str(uuid.uuid4())
    saved_name = f"{session_id}_original{os.path.splitext(file.filename or '')[1] or '.pcap'}"
    saved_path = os.path.join(UPLOAD_DIR, saved_name)
    os.makedirs(UPLOAD_DIR, exist_ok=True)

    with open(saved_path, "wb") as out_file:
        content = await file.read()
        out_file.write(content)

    db = get_db_manager()
    with db.get_session() as session:
        session_record = Session(
            session_id=session_id,
            filename=file.filename,
            file_size_bytes=size,
            total_flows=0,
            status="processing",
        )
        session.add(session_record)
        session.commit()

    # Queue Celery task
    try:
        from worker.tasks.analysis_tasks import analyze_traffic_task
        analyze_traffic_task.delay(saved_path, session_id, os.getenv("NETSENTINEL_DEFAULT_MODEL", "lstm"))
    except Exception as exc:
        logger.warning("Celery task queueing failed: %s", exc)

    logger.info("Queued analysis for session_id=%s file=%s", session_id, file.filename)
    return {
        "session_id": session_id,
        "status": "processing",
        "timestamp": datetime.utcnow().isoformat(),
    }


@router.get("/status/{session_id}", response_model=SessionStatus)
async def get_status(session_id: str):
    """
    Return processing status, progress, and current_step for a session.
    Status is resolved from Redis if available, otherwise from PostgreSQL.
    """
    redis_status = None
    redis_progress = None
    redis_step = None
    try:
        import redis
        r = redis.Redis.from_url(os.getenv("REDIS_URL", "redis://localhost:6379/0"))
        redis_status = r.get(f"session:{session_id}:status")
        redis_progress = r.get(f"session:{session_id}:progress")
        redis_step = r.get(f"session:{session_id}:current_step")
        if redis_status:
            redis_status = redis_status.decode("utf-8")
        if redis_progress:
            redis_progress = float(redis_progress.decode("utf-8"))
        if redis_step:
            redis_step = redis_step.decode("utf-8")
    except Exception as exc:
        logger.debug("Redis unavailable for status lookup: %s", exc)

    db = get_db_manager()
    with db.get_session() as session:
        session_record = (
            session.query(Session).filter(Session.session_id == session_id).first()
        )

        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session '{session_id}' not found",
            )

        effective_status = redis_status or session_record.status
        effective_progress = redis_progress if redis_progress is not None else (
            100.0 if effective_status == "completed" else 0.0
        )
        effective_step = redis_step

        return SessionStatus(
            session_id=session_id,
            status=effective_status,
            progress=effective_progress,
            current_step=effective_step,
        )


@router.get("/results/{session_id}", response_model=PredictionResponse)
async def get_results(session_id: str):
    """
    Retrieve completed analysis results for a session.
    Returns all predictions formatted with timelines and explanations.
    """
    db = get_db_manager()
    with db.get_session() as session:
        session_record = (
            session.query(Session).filter(Session.session_id == session_id).first()
        )
        if not session_record:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Session '{session_id}' not found",
            )

        if session_record.status != "completed":
            raise HTTPException(
                status_code=status.HTTP_425_TOO_EARLY,
                detail=f"Session '{session_id}' is still processing (status: {session_record.status})",
            )

        prediction_records = (
            session.query(Prediction)
            .filter(Prediction.session_id == session_id)
            .order_by(Prediction.time_window_start.asc())
            .all()
        )

        if not prediction_records:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"No predictions found for session '{session_id}'",
            )

        predictions: List[PredictionItem] = []
        for rec in prediction_records:
            top_features = [
                TopFeature(feature=item.get("feature", ""), shap_value=float(item.get("shap_value", 0.0)))
                for item in (rec.top_features or {}).get("features", [])
            ]
            predictions.append(
                PredictionItem(
                    time_window=f"{rec.time_window_start.isoformat()} - {rec.time_window_end.isoformat()}",
                    infiltration_probability=float(rec.infiltration_prob),
                    predicted_stage=rec.predicted_stage,
                    mitre_techniques=rec.mitre_techniques or [],
                    top_features=top_features,
                    flagged_flows=rec.explanation.get("flagged_flows", []) if isinstance(rec.explanation, dict) else [],
                )
            )

        timeline = [p.model_dump() for p in predictions]
        return PredictionResponse(
            session_id=session_id,
            timestamp=datetime.utcnow(),
            predictions=predictions,
            timeline=timeline,
        )
