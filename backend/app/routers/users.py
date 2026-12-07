
from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from sqlalchemy import text
from jose import JWTError

from app.database import get_db
from app.schemas import UserResponse
from app.utils.token import decode_access_token

router = APIRouter(prefix="/users", tags=["Users"])

security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    token = credentials.credentials

    try:
        payload = decode_access_token(token)
        user_id = int(payload.get("sub"))
    except (JWTError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token"
        )

    user = db.execute(
        text("""
            SELECT id, full_name, username, email,
                   is_admin, email_verified, is_active
            FROM users
            WHERE id = :user_id
        """),
        {"user_id": user_id}
    ).mappings().first()

    if not user or not user["is_active"]:
        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return dict(user)


@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: dict = Depends(get_current_user)
):
    return current_user
