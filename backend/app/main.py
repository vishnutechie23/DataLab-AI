
from fastapi import FastAPI
from sqlalchemy import text

from app.database import engine
from app.routers.auth import router as auth_router

from app.routers.login import router as login_router

from app.routers.users import router as users_router

from app.routers.admin import router as admin_router

from app.routers.upload import router as upload_router

from app.routers.activity import router as activity_router

app = FastAPI(
    title="DataLab AI API",
    description="Backend API for DataLab AI",
    version="1.0.0"
)
# Register authentication routes
app.include_router(auth_router)
app.include_router(login_router)
app.include_router(users_router)
app.include_router(admin_router)
app.include_router(upload_router)
app.include_router(activity_router)


@app.get("/")
def home():
    return {
        "message": "Welcome to DataLab AI API",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.get("/db-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "message": "PostgreSQL connected successfully!",
            "status": "connected"
        }

    except Exception as e:
            print("DATABASE ERROR:", repr(e))
            return {
                "message": "Database connection failed.",
                "status": "disconnected"
            }
