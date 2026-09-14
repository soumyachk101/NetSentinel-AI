"""Application configuration using Pydantic Settings."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "NetSentinel AI"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    SECRET_KEY: str = "change-me-in-production"

    DATABASE_URL: str = "postgresql://netsentinel:netsentinel@localhost:5432/netsentinel"
    REDIS_URL: str = "redis://localhost:6379/0"

    MODEL_PATH: str = "models/lstm_dynamics.pt"
    SCALER_PATH: str = "models/scaler.pkl"
    STAGE_CLASSIFIER_PATH: str = "models/stage_classifier.pt"

    MAX_UPLOAD_SIZE_MB: int = 500
    MAX_CONCURRENT_JOBS: int = 3
    UPLOAD_DIR: str = "uploads/raw/"
    PROCESSED_DIR: str = "uploads/processed/"
    RESULTS_DIR: str = "uploads/results/"

    TIME_WINDOW_SECONDS: int = 60
    PREDICTION_HORIZON: int = 5
    INFILTRATION_THRESHOLD: float = 0.7
    STATE_VECTOR_DIMS: int = 32

    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/netsentinel.log"

    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/1"

    USE_CUDA: bool = False
    CUDA_DEVICE_ID: int = 0


settings = Settings()
