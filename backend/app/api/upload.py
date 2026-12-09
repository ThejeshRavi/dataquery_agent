
from fastapi import APIRouter, UploadFile, File, HTTPException
from starlette.concurrency import run_in_threadpool

from backend.app.services.file_service import (
    read_file,
    generate_metadata
)

from backend.app.services.database_service import save_dataset


router = APIRouter(
    prefix="/api",
    tags=["File Upload"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024


def process_file(filename: str, content: bytes) -> dict:

    df = read_file(filename, content)

    metadata = generate_metadata(df)

    dataset = save_dataset(df, filename)

    return {
        "dataset_id": dataset["dataset_id"],
        "table_name": dataset["table_name"],
        "metadata": metadata
    }


@router.post("/upload")
async def upload_file(file: UploadFile = File(...)):

    try:

        content = await file.read(MAX_FILE_SIZE + 1)

        if len(content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit."
            )

        if not content:

            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        result = await run_in_threadpool(
            process_file,
            file.filename or "",
            content
        )

        return {
            "status": "success",
            "filename": file.filename,
            "file_size_bytes": len(content),
            **result
        }

    except HTTPException:

        raise

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:

        raise HTTPException(
            status_code=422,
            detail="Unable to process or store the dataset."
        )

    finally:

        await file.close()
