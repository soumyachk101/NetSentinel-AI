"""
NetSentinel AI — FastAPI Main Application.

This module provides the REST API for the NetSentinel AI system.
Endpoints are defined in api/routes/ and mounted here.
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from api.middleware.logging import setup_logging
from api.routes import analysis, datasets, health, history, status


@asynccontextmanager
async def lifespan(app: FastAPI):
 """Application lifespan events."""
 # Startup
 setup_logging()
 os.makedirs("uploads/raw", exist_ok=True)
 os.makedirs("uploads/processed", exist_ok=True)
 os.makedirs("uploads/results", exist_ok=True)
 os.makedirs("logs", exist_ok=True)
 yield
 # Shutdown
 pass


def create_app() -> FastAPI:
 """Create and configure the FastAPI application."""
 app = FastAPI(
 title="NetSentinel AI",
 description="AI-based Network Attack Forecasting using World Models",
 version="1.0.0",
 lifespan=lifespan,
 )

 # CORS middleware
 origins = os.getenv("CORS_ORIGINS", "http://localhost:8501").split(","")
 app.add_middleware(
 CORSMiddleware,
 allow_origins=[o.strip() for o in origins],
 allow_credentials=False,
 allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
 allow_headers=["Content-Type", "Authorization"],
 )

 # Include routers — route paths in modules are relative (e.g. "/analyze"),
 # the "/api/v1" prefix is applied here (senior convention: prefix once).
 app.include_router(analysis.router, prefix="/api/v1", tags=["analyze"])
 app.include_router(status.router, prefix="/api/v1", tags=["status"])
 app.include_router(datasets.router, prefix="/api/v1", tags=["datasets"])
 app.include_router(history.router, prefix="/api/v1", tags=["history"])
 app.include_router(health.router, prefix="/api/v1", tags=["health"])

 return app


app = create_app()
