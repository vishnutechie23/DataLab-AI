
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError

from app.database import get_db
from app.schemas import UserRegister, UserResponse
from app.utils.security import hash_password

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=UserResponse, status_code=201)
def register_user(user: UserRegister, db: Session = Depends(get_db)):

    # Check whether username or email already exists
    existing_user = db.execute(
        text("""
            SELECT id FROM users
            WHERE LOWER(username) = LOWER(:username)
            OR LOWER(email) = LOWER(:email)
        """),
        {
            "username": user.username,
            "email": user.email
        }
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username or email already registered"
        )

    try:
        result = db.execute(
            text("""
                INSERT INTO users (
                    full_name,
                    username,
                    email,
                    hashed_password
                )
                VALUES (
                    :full_name,
                    :username,
                    :email,
                    :hashed_password
                )
                RETURNING id, full_name, username, email,
                          is_admin, email_verified
            """),
            {
                "full_name": user.full_name,
                "username": user.username,
                "email": user.email.lower(),
                "hashed_password": hash_password(user.password)
            }
        )

        new_user = result.mappings().one()
        db.commit()

        return dict(new_user)

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Username or email already registered"
        )
