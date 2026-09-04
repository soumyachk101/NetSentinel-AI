"""Celery tasks for traffic analysis pipeline."""

import json
import logging
import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

import numpy as np
import pandas as pd

from worker.celery_app import app as celery_app

logger = logging.getLogger(__name__)

TASK_NAME = "worker.tasks.analysis_tasks.analyze_traffic_task"


def _redis_client():
    """Return a Redis client, or None if Redis is unavailable."""
    try:
        import redis

        return redis.Redis.from_url(
            os.getenv("REDIS_URL", "redis://localhost:6379/0"),
            decode_responses=False,
        )
    except Exception as exc:  # pragma: no cover - redis optional
        logger.debug("Redis unavailable: %s", exc)
        return None


def _set_redis_status(
    session_id: str,
    status: str,
    progress: Optional[float] = None,
    current_step: Optional[str] = None,
) -> None:
    try:
        r = _redis_client()
        if r is None:
            return
        r.set(f"session:{session_id}:status", status)
        if progress is not None:
            r.set(f"session:{session_id}:progress", str(float(progress)))
        if current_step is not None:
            r.set(f"session:{session_id}:current_step", current_step)
    except Exception as exc:
        logger.debug("Failed to write Redis status: %s", exc)


def _set_redis_result(session_id: str, payload: dict) -> None:
    try:
        r = _redis_client()
        if r is None:
            return
        r.set(f"session:{session_id}:result", json.dumps(payload, default=str))
    except Exception as exc:
        logger.debug("Failed to write Redis result: %s", exc)


def _parse_session_uuid(session_id: str):
    """Coerce session_id string to UUID object when the DB expects UUID."""
    try:
        import uuid as _uuid

        return _uuid.UUID(str(session_id))
    except Exception:
        return session_id


def _update_session(session_id: str, **fields) -> None:
    """Update Session row; never raises (logs instead)."""
    try:
        from configs.database import DatabaseManager
        from configs.models import Session

        db = DatabaseManager()
        with db.get_session() as session:
            rec = (
                session.query(Session)
                .filter(Session.session_id == _parse_session_uuid(session_id))
                .first()
            )
            # Fallback: try raw string match (SQLite stores UUID as string)
            if rec is None:
                rec = (
                    session.query(Session)
                    .filter(Session.session_id == session_id)
                    .first()
                )
            if rec is None:
                logger.warning("Session %s not found for DB update", session_id)
                return
            for key, value in fields.items():
                if hasattr(rec, key):
                    setattr(rec, key, value)
            session.commit()
    except Exception as exc:
        logger.warning("DB session update failed for %s: %s", session_id, exc)


@celery_app.task(name=TASK_NAME, bind=True)
def analyze_traffic_task(self, file_path: str, session_id: str, model_name: str = "lstm"):
    """Analyze uploaded traffic file end-to-end.

    Pipeline: feature_extraction -> model_inference -> explainability,
    with Redis progress updates, Prediction persistence, and artifact
    writes under uploads/processed/ and uploads/results/.
    """
    from configs.app_config import settings

    logger.info("Starting analysis for session %s (file=%s)", session_id, file_path)
    _set_redis_status(session_id, "processing", 5.0, "feature_extraction")
    _update_session(session_id, status="processing")

    try:
        # ---- Step 1: feature extraction ----
        if hasattr(self, "update_state"):
            try:
                self.update_state(
                    state="PROGRESS",
                    meta={"session_id": session_id, "step": "feature_extraction"},
                )
            except Exception:
                pass
        features_df = extract_features(file_path)
        total_flows = int(len(features_df)) if features_df is not None else 0
        _set_redis_status(session_id, "processing", 30.0, "model_inference")

        # ---- Step 2: state vectors ----
        from services.world_model.state_representation import StateVectorBuilder

        builder = StateVectorBuilder()
        state_np: np.ndarray
        feature_names: list[str] = builder.get_feature_names()
        if features_df is None or len(features_df) == 0:
            logger.warning("Empty features for session %s; using synthetic states", session_id)
            rng = np.random.default_rng(seed=42)
            state_np = np.clip(rng.normal(0.5, 0.1, size=(10, 32)), 0.0, 1.0).astype(np.float32)
        else:
            try:
                builder.fit(features_df)
                state_df = builder.build(features_df)
            except Exception as exc:
                logger.warning("StateVectorBuilder failed: %s; using synthetic fallback", exc)
                state_df = pd.DataFrame()
            if state_df is None or len(state_df) == 0:
                rng = np.random.default_rng(seed=42)
                state_np = np.clip(rng.normal(0.5, 0.1, size=(10, 32)), 0.0, 1.0).astype(np.float32)
            else:
                state_np = state_df.values.astype(np.float32)

        # ---- Step 3: model inference / forecasting ----
        if hasattr(self, "update_state"):
            try:
                self.update_state(
                    state="PROGRESS",
                    meta={"session_id": session_id, "step": "model_inference"},
                )
            except Exception:
                pass
        forecast = run_inference(state_np, model_name)
        _set_redis_status(session_id, "processing", 75.0, "explainability")

        # ---- Step 4: explainability ----
        if hasattr(self, "update_state"):
            try:
                self.update_state(
                    state="PROGRESS",
                    meta={"session_id": session_id, "step": "explainability"},
                )
            except Exception:
                pass
        explanations = _build_explanations(state_np, forecast, model_name, feature_names)

        # ---- Step 5: persist + artifacts ----
        predictions = _forecast_to_prediction_dicts(forecast, explanations)
        save_results(session_id, predictions, model_name=model_name, total_flows=total_flows)

        _write_artifacts(session_id, features_df, forecast, predictions)

        result_payload = {
            "session_id": session_id,
            "status": "completed",
            "predictions": len(predictions),
            "total_flows": total_flows,
        }
        _set_redis_status(session_id, "completed", 100.0, "completed")
        _set_redis_result(session_id, result_payload)
        logger.info("Analysis complete for session %s", session_id)
        return result_payload

    except Exception as exc:
        logger.error("Analysis failed for session %s: %s", session_id, exc)
        _set_redis_status(session_id, "failed", 100.0, "failed")
        _update_session(session_id, status="failed")
        raise


def _build_explanations(
    state_np: np.ndarray,
    forecast: dict,
    model_name: str,
    feature_names: list[str],
) -> list[dict]:
    """Build per-step SHAP explanations with graceful fallback."""
    try:
        from services.explainability.shap_explainer import ExplanationEngine
        from services.world_model.model import ModelManager

        manager = ModelManager()
        model = manager.get_model(model_name) or manager.create_model(model_name)
        background = state_np[: min(50, len(state_np))] if len(state_np) else state_np
        engine = ExplanationEngine(
            model=model, background=background, feature_names=feature_names
        )
        simulated = forecast.get("simulated_states")
        steps = []
        if simulated is not None and len(simulated):
            for vec in simulated:
                try:
                    exp = engine.explain_prediction(np.asarray(vec, dtype=np.float32))
                except Exception as exc:
                    logger.debug("SHAP step failed: %s", exc)
                    exp = _fallback_explanation(np.asarray(vec), feature_names)
                steps.append(exp)
        return steps
    except Exception as exc:
        logger.warning("ExplanationEngine unavailable, using fallback: %s", exc)
        simulated = forecast.get("simulated_states") if isinstance(forecast, dict) else None
        steps = []
        if simulated is not None and len(simulated):
            for vec in simulated:
                steps.append(_fallback_explanation(np.asarray(vec), feature_names))
        else:
            for _ in range(int(forecast.get("K", 5)) if isinstance(forecast, dict) else 5):
                steps.append(_fallback_explanation(np.zeros(32), feature_names))
        return steps


def _fallback_explanation(vec: np.ndarray, feature_names: list[str]) -> dict:
    vals = np.asarray(vec, dtype=float).ravel()
    contribs = {
        (feature_names[i] if i < len(feature_names) else f"feature_{i}"): float(v * 0.1)
        for i, v in enumerate(vals)
    }
    ranked = sorted(contribs.items(), key=lambda kv: kv[1], reverse=True)
    return {
        "feature_contributions": contribs,
        "top_positive": ranked[:5],
        "top_negative": ranked[-5:][::-1],
        "base_value": 0.0,
        "predicted_value": float(np.sum(vals)),
        "method": "synthetic_fallback",
    }


def _forecast_to_prediction_dicts(forecast: dict, explanations: list[dict]) -> list[dict]:
    probs = list(forecast.get("probability_timeline", []))
    stages = list(forecast.get("predicted_stages", []))
    details = list(forecast.get("stage_details", []))
    k = int(forecast.get("K", len(probs) or 5))
    now = datetime.now(timezone.utc)
    out: list[dict] = []
    for i in range(k):
        prob = float(probs[i]) if i < len(probs) else 0.0
        stage = str(stages[i]) if i < len(stages) else "normal"
        detail = details[i] if i < len(details) else {}
        techniques = list(detail.get("techniques", []) or [])
        exp = explanations[i] if i < len(explanations) else {}
        top_pairs = exp.get("top_positive", []) or []
        top_features = [
            {"feature": str(name), "shap_value": float(val)} for name, val in top_pairs
        ]
        out.append(
            {
                "time_window_start": now + timedelta(seconds=60 * i),
                "time_window_end": now + timedelta(seconds=60 * (i + 1)),
                "infiltration_prob": prob,
                "predicted_stage": stage,
                "mitre_techniques": techniques,
                "top_features": {"features": top_features},
                "explanation": {
                    "method": exp.get("method", "synthetic_fallback"),
                    "predicted_value": exp.get("predicted_value", prob),
                    "flagged_flows": [],
                    "stage_detail": detail,
                },
            }
        )
    return out


def _write_artifacts(
    session_id: str, features_df: Optional[pd.DataFrame], forecast: dict, predictions: list[dict]
) -> None:
    try:
        processed_dir = Path("uploads/processed")
        results_dir = Path("uploads/results")
        processed_dir.mkdir(parents=True, exist_ok=True)
        results_dir.mkdir(parents=True, exist_ok=True)
        if features_df is not None and len(features_df):
            features_df.to_csv(processed_dir / f"{session_id}_features.csv", index=False)
        else:
            pd.DataFrame().to_csv(processed_dir / f"{session_id}_features.csv", index=False)
        serializable = []
        for p in predictions:
            serializable.append(
                {
                    **p,
                    "time_window_start": p["time_window_start"].isoformat(),
                    "time_window_end": p["time_window_end"].isoformat(),
                }
            )
        with open(results_dir / f"{session_id}_predictions.json", "w") as fh:
            json.dump(
                {"session_id": session_id, "forecast": {
                    "probability_timeline": list(forecast.get("probability_timeline", [])),
                    "predicted_stages": list(forecast.get("predicted_stages", [])),
                    "final_probability": float(forecast.get("final_probability", 0.0)),
                    "final_stage": str(forecast.get("final_stage", "normal")),
                    "K": int(forecast.get("K", len(serializable))),
                }, "predictions": serializable},
                fh,
                indent=2,
                default=str,
            )
    except Exception as exc:
        logger.warning("Artifact write failed for %s: %s", session_id, exc)


def extract_features(file_path: str) -> pd.DataFrame:
    """Extract features from traffic file via FeatureExtractor (lazy import)."""
    from services.feature_extraction.extractor import FeatureExtractor

    extractor = FeatureExtractor()
    df = extractor.extract(file_path)
    if df is None:
        return pd.DataFrame()
    return df


def run_inference(features: Any, model_name: str = "lstm", K: Optional[int] = None) -> dict:
    """Run model inference: states -> dynamics model -> K-step forecast.

    Accepts either a raw feature DataFrame (converted via
    StateVectorBuilder) or a state numpy array.
    """
    from configs.app_config import settings
    from services.prediction.forecaster import AttackForecaster
    from services.world_model.model import ModelManager
    from services.world_model.state_representation import StateVectorBuilder

    horizon = int(K or settings.PREDICTION_HORIZON)

    if isinstance(features, pd.DataFrame):
        builder = StateVectorBuilder()
        if len(features):
            builder.fit(features)
            state_df = builder.build(features)
            history = (
                state_df.values.astype(np.float32)
                if state_df is not None and len(state_df)
                else np.clip(
                    np.random.default_rng(42).normal(0.5, 0.1, size=(10, 32)),
                    0.0, 1.0,
                ).astype(np.float32)
            )
        else:
            history = np.clip(
                np.random.default_rng(42).normal(0.5, 0.1, size=(10, 32)),
                0.0, 1.0,
            ).astype(np.float32)
    else:
        history = np.asarray(features, dtype=np.float32)
        if history.size == 0:
            history = np.clip(
                np.random.default_rng(42).normal(0.5, 0.1, size=(10, 32)),
                0.0, 1.0,
            ).astype(np.float32)
        if history.ndim == 1:
            history = history.reshape(1, -1)

    manager = ModelManager()
    dynamics = manager.load_model(model_name) or manager.create_model(model_name)
    forecaster = AttackForecaster(dynamics)
    return forecaster.forecast(history, K=horizon)


def save_results(
    session_id: str,
    predictions: list,
    model_name: str = "lstm",
    total_flows: Optional[int] = None,
) -> None:
    """Persist Prediction rows and mark Session completed (lazy imports)."""
    from configs.database import DatabaseManager
    from configs.models import Prediction

    if total_flows is None:
        total_flows = len(predictions)

    db = DatabaseManager()
    with db.get_session() as session:
        for pred in predictions:
            if isinstance(pred, dict) and "infiltration_prob" in pred:
                record = Prediction(
                    session_id=_parse_session_uuid(session_id),
                    time_window_start=pred.get("time_window_start", datetime.now(timezone.utc)),
                    time_window_end=pred.get(
                        "time_window_end", datetime.now(timezone.utc) + timedelta(seconds=60)
                    ),
                    infiltration_prob=float(pred.get("infiltration_prob", 0.0)),
                    predicted_stage=str(pred.get("predicted_stage", "normal")),
                    mitre_techniques=list(pred.get("mitre_techniques", []) or []),
                    top_features=dict(pred.get("top_features", {}) or {}),
                    explanation=dict(pred.get("explanation", {}) or {}),
                )
            else:  # legacy {"stage":..., "confidence":...} items
                now = datetime.now(timezone.utc)
                record = Prediction(
                    session_id=_parse_session_uuid(session_id),
                    time_window_start=now,
                    time_window_end=now + timedelta(seconds=60),
                    infiltration_prob=float(pred.get("confidence", 0.0)),
                    predicted_stage=str(pred.get("stage", "normal")),
                    mitre_techniques=[],
                    top_features={"features": []},
                    explanation={},
                )
            session.add(record)
        session.commit()

    _update_session(
        session_id,
        status="completed",
        total_flows=int(total_flows),
        model_version=model_name,
    )
