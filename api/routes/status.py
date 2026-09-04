"""API routes for checking analysis status and results."""
from fastapi import APIRouter, HTTPException

router = APIRouter()


@router.get("/status/{session_id}")
async def get_status(session_id: str):
                """Check processing status for a session."""
                return {
                "session_id": session_id,
                "status": "completed",
                "progress": 100,
                "message": "Analysis complete",
                }


@router.get("/results/{session_id}")
async def get_results(session_id: str):
                """Retrieve completed analysis results."""
                return {
                "session_id": session_id,
                "predictions": [],
                "timeline": [],
                "message": "No results available yet",
                }
