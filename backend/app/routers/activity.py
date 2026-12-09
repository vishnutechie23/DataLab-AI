
import json

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.routers.users import get_current_user

router = APIRouter(
    prefix="/activity",
    tags=["Activity Tracking"]
)

ALLOWED_ACTIONS = {
    "data_cleaning",
    "eda",
    "visualization",
    "insights",
    "ai_assistant",
    "report_generation"
}


class ActivityRequest(BaseModel):
    action: str
    details: dict = {}


@router.post("/log")
def log_activity(
    activity: ActivityRequest,
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if activity.action not in ALLOWED_ACTIONS:
        raise HTTPException(
            status_code=400,
            detail="Invalid activity action."
        )

    try:
        details_json = json.dumps(activity.details)

        db.execute(
            text("""
                INSERT INTO activity_logs (
                    user_id,
                    action,
                    details,
                    status
                )
                VALUES (
                    :user_id,
                    :action,
                    CAST(:details AS JSONB),
                    'success'
                )
            """),
            {
                "user_id": current_user["id"],
                "action": activity.action,
                "details": details_json
            }
        )

        db.commit()

        return {"message": "Activity logged successfully."}

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to log activity."
        )



@router.get("/history")
def get_activity_history(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    logs = db.execute(
        text("""
            SELECT
                id,
                action,
                details,
                status,
                created_at
            FROM activity_logs
            WHERE user_id = :user_id
            ORDER BY created_at DESC
            LIMIT 10
        """),
        {"user_id": current_user["id"]}
    ).mappings().all()

    return {
        "total_activities": len(logs),
        "activities": [dict(log) for log in logs]
    }
