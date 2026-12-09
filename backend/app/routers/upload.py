
import os
import json
import tempfile
from pathlib import Path

import pandas as pd

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.database import get_db
from app.routers.users import get_current_user


router = APIRouter(
    prefix="/uploads",
    tags=["Dataset Upload"]
)

ALLOWED_EXTENSIONS = {".csv", ".xlsx", ".xls"}
MAX_FILE_SIZE = 25 * 1024 * 1024  # 25 MB
CHUNK_SIZE = 1024 * 1024  # 1 MB


@router.post("/")
def upload_dataset(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    # File validation
    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX and XLS files are supported."
        )

    temp_path = None

    try:
        # Save uploaded file temporarily with size validation
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:

            temp_path = temp_file.name
            file_size = 0

            while True:
                chunk = file.file.read(CHUNK_SIZE)

                if not chunk:
                    break

                file_size += len(chunk)

                if file_size > MAX_FILE_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="File size exceeds the 25 MB upload limit."
                    )

                temp_file.write(chunk)

        # Empty file validation
        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # Read dataset
        try:
            if extension == ".csv":
                df = pd.read_csv(temp_path)
            else:
                df = pd.read_excel(temp_path)

        except pd.errors.EmptyDataError:
            raise HTTPException(
                status_code=400,
                detail="The uploaded file contains no data."
            )

        except pd.errors.ParserError:
            raise HTTPException(
                status_code=400,
                detail="Invalid CSV structure. Please check your file."
            )

        except UnicodeDecodeError:
            raise HTTPException(
                status_code=400,
                detail="Unable to read CSV encoding. Please use UTF-8 encoding."
            )

        except Exception:
            raise HTTPException(
                status_code=400,
                detail="Unable to read the file. Please check the file format."
            )

        # Dataset validation
        if df.empty or len(df.columns) == 0:
            raise HTTPException(
                status_code=400,
                detail="The uploaded dataset contains no data."
            )

        row_count = int(df.shape[0])
        column_count = int(df.shape[1])

        # Save upload metadata
        result = db.execute(
            text("""
                INSERT INTO dataset_uploads (
                    user_id,
                    filename,
                    file_extension,
                    file_size_bytes,
                    row_count,
                    column_count,
                    status
                )
                VALUES (
                    :user_id,
                    :filename,
                    :extension,
                    :file_size,
                    :row_count,
                    :column_count,
                    'success'
                )
                RETURNING id
            """),
            {
                "user_id": current_user["id"],
                "filename": filename,
                "extension": extension,
                "file_size": file_size,
                "row_count": row_count,
                "column_count": column_count
            }
        )

        upload_id = result.scalar_one()

        # Save activity log
        details = json.dumps({
            "upload_id": upload_id,
            "filename": filename,
            "file_size_bytes": file_size,
            "row_count": row_count,
            "column_count": column_count
        })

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
                    'dataset_upload',
                    CAST(:details AS JSONB),
                    'success'
                )
            """),
            {
                "user_id": current_user["id"],
                "details": details
            }
        )

        db.commit()

        return {
            "message": "Dataset uploaded successfully.",
            "upload_id": upload_id,
            "filename": filename,
            "file_size_bytes": file_size,
            "row_count": row_count,
            "column_count": column_count
        }

    except HTTPException:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Unable to process the uploaded dataset."
        )

    finally:
        # Remove temporary file
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        file.file.close()


@router.get("/history")
def get_upload_history(
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    uploads = db.execute(
        text("""
            SELECT
                id,
                filename,
                file_extension,
                file_size_bytes,
                row_count,
                column_count,
                uploaded_at,
                status
            FROM dataset_uploads
            WHERE user_id = :user_id
            ORDER BY uploaded_at DESC
        """),
        {
            "user_id": current_user["id"]
        }
    ).mappings().all()

    return {
        "total_datasets": len(uploads),
        "uploads": [dict(upload) for upload in uploads]
    }
