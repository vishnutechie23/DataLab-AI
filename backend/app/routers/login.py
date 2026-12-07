
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.schemas import UserLogin
from app.utils.security import verify_password
from app.utils.token import create_access_token

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/login")
def login_user(user: UserLogin, db: Session = Depends(get_db)):

    # Find user by username or email
    db_user = db.execute(
        text("""
            SELECT id, username, email, hashed_password, is_active
            FROM users
            WHERE LOWER(username) = LOWER(:identifier)
            OR LOWER(email) = LOWER(:identifier)
        """),
        {"identifier": user.identifier}
    ).mappings().first()

    if not db_user or not verify_password(
        user.password, db_user["hashed_password"]
    ):
        raise HTTPException(
            status_code=401,
            detail="Invalid username/email or password"
        )

    if not db_user["is_active"]:
        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    # Update last login time
    db.execute(
        text("""
            UPDATE users
            SET last_login_at = CURRENT_TIMESTAMP
            WHERE id = :user_id
        """),
        {"user_id": db_user["id"]}
    )

    db.commit()

    # Generate JWT token
    access_token = create_access_token(db_user["id"])

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user["id"],
            "username": db_user["username"],
            "email": db_user["email"]
        }
    }
