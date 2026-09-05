"""API routes for analysis history.

SECURITY NOTE: These endpoints are currently disabled because the Session
and Prediction models do not have an owner/tenant column. Without owner
scoping, GET /history would disclose every user's sessions and DELETE
/history would allow any caller to wipe the entire database.

Re-enable after:
1. Adding owner_id to sessions and predictions.
2. Backfilling ownership from the auth layer.
3. Adding a FastAPI Depends(get_current_user) gate.
"""
import logging
from typing import List, Optional

from fastapi import APIRouter, HTTPException, status

from db.session import DatabaseManager

logger = logging.getLogger(__name__)

router = APIRouter()

_db_manager: Optional[DatabaseManager] = None


def get_db_manager() -> DatabaseManager:
 global _db_manager
 if _db_manager is None:
 _db_manager = DatabaseManager()
 return _db_manager


@router.get("/history")
async def get_history_disabled():
 logger.warning("GET /history called but endpoint is disabled pending owner scoping")
 raise HTTPException(
 status_code=status.HTTP_501_NOT_IMPLEMENTED,
 detail="History endpoint is disabled. Requires owner-scoped sessions.",
 )


@router.delete("/history")
async def clear_history_disabled():
 logger.warning("DELETE /history called but endpoint is disabled pending owner scoping")
 raise HTTPException(
 status_code=status.HTTP_501_NOT_IMPLEMENTED,
 detail="History clear is disabled. Requires authenticated user scoping.",
 )
