
from fastapi import APIRouter, HTTPException

from backend.app.services.persistence_service import (
    list_history,
    get_operation_history
)


router = APIRouter(
    prefix="/api/history",
    tags=["Operation History"]
)


@router.get("")
def history(dataset_id: str | None = None):

    records = list_history(dataset_id)

    return {
        "returned_operations": len(records),
        "operations": records
    }


@router.get("/{operation_id}")
def operation_details(operation_id: str):

    try:

        return get_operation_history(operation_id)

    except ValueError as exc:

        raise HTTPException(
            status_code=404,
            detail=str(exc)
        )
