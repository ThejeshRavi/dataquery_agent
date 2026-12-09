
from typing import Literal

from fastapi import APIRouter, HTTPException

from fastapi.responses import Response

from backend.app.services.export_service import (
    export_dataset
)


router = APIRouter(
    prefix="/api/export",
    tags=["Data Export"]
)


@router.get("/{dataset_id}")
def download_dataset(
    dataset_id: str,
    format: Literal["csv", "xlsx"] = "csv",
    include_record_id: bool = False
):

    try:

        result = export_dataset(
            dataset_id,
            format,
            include_record_id
        )

        return Response(
            content=result["content"],
            media_type=result["media_type"],
            headers={
                "Content-Disposition": (
                    'attachment; filename="'
                    + result["filename"]
                    + '"'
                )
            }
        )

    except ValueError as exc:

        raise HTTPException(
            status_code=400,
            detail=str(exc)
        )
