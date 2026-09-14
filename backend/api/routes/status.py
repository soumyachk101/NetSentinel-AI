"""Legacy status routes — deprecated.

All status/result endpoints now live in api/routes/analysis.py
(/api/v1/status/{session_id}, /api/v1/results/{session_id}).
This module keeps an empty router so `from api.routes import status`
and `app.include_router(status.router, ...)` keep working without
route collisions.
"""
from fastapi import APIRouter

router = APIRouter()
