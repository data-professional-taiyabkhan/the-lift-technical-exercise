# app/routes/checkins.py

import logging
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, HTTPException, Query
from postgrest import APIError
from supabase import Client

# These helpers depend on The Lift's actual authentication and data model.
from app.dependencies import (
    get_current_user,
    get_user_scoped_supabase,
    user_can_access_child,
)

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/checkins")
def get_checkins(
    child_id: str = Query(..., min_length=1),
    days: int = Query(default=7, ge=1, le=30),
    page_size: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
    current_user=Depends(get_current_user),
    supabase: Client = Depends(get_user_scoped_supabase),
):
    # This must check the real teacher/school/child access rules.
    if not user_can_access_child(current_user, child_id):
        raise HTTPException(
            status_code=403,
            detail="You are not allowed to access these check-ins",
        )

    end_time = datetime.now(timezone.utc)
    start_time = end_time - timedelta(days=days)

    try:
        response = (
            supabase.table("check_ins")
            .select("id, child_id, created_at, mood_score, note")
            .eq("child_id", child_id)
            .gte("created_at", start_time.isoformat())
            .lte("created_at", end_time.isoformat())
            .order("created_at", desc=True)
            .range(offset, offset + page_size - 1)
            .execute()
        )
    except APIError as exc:
        # Keep child details out of the log and the error sent to the user.
        error_code = getattr(exc, "code", "unknown")
        logger.error("Supabase check-ins request failed: %s", error_code)
        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve check-ins",
        ) from exc

    return {
        "data": response.data,
        "offset": offset,
        "page_size": page_size,
    }