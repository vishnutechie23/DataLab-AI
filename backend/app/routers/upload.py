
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


@router.post("/")
def upload_dataset(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    db: Session = Depends(get_db)
):

    filename = Path(file.filename or "").name
    extension = Path(filename).suffix.lower()

    if not filename or extension not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Only CSV, XLSX and XLS files are supported."
        )

    temp_path = None

    try:
        # Save upload temporarily
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=extension
        ) as temp_file:

            temp_path = temp_file.name
            file_size = 0

            while True:
                chunk = file.file.read(1024 * 1024)

                if not chunk:
                    break

                file_size += len(chunk)
                temp_file.write(chunk)

        if file_size == 0:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        # Read dataset for metadata
        if extension == ".csv":
            df = pd.read_csv(temp_path)
        else:
            df = pd.read_excel(temp_path)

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
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        file.file.close()
