
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.routers.users import get_current_user

router = APIRouter(prefix="/admin", tags=["Admin"])


def require_admin(
    current_user: dict = Depends(get_current_user)
):
    if not current_user["is_admin"]:
        raise HTTPException(
            status_code=403,
            detail="Admin access required"
        )

    return current_user


@router.get("/users")
def get_all_users(
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    users = db.execute(
        text("""
            SELECT id, full_name, username, email,
                   is_active, is_admin, email_verified,
                   created_at, last_login_at
            FROM users
            ORDER BY created_at DESC
        """)
    ).mappings().all()

    return {
        "total_users": len(users),
        "users": [dict(user) for user in users]
    }


# logs

@router.get("/activity-logs")
def get_activity_logs(
    admin: dict = Depends(require_admin),
    db: Session = Depends(get_db)
):
    logs = db.execute(
        text("""
            SELECT
                al.id,
                al.user_id,
                u.username,
                al.action,
                al.details,
                al.status,
                al.created_at
            FROM activity_logs al
            JOIN users u ON u.id = al.user_id
            ORDER BY al.created_at DESC
            LIMIT 500
        """)
    ).mappings().all()

    return {
        "total_logs": len(logs),
        "activity_logs": [dict(log) for log in logs]
    }
