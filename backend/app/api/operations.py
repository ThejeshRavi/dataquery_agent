
from fastapi import APIRouter, HTTPException

from backend.app.schemas.operation_schema import (
    OperationRequest
)

from backend.app.services.operation_service import (
    execute_operation
)


router = APIRouter(
    prefix="/api",
    tags=["Data Operations"]
)


@router.post("/operations")
def run_operation(request: OperationRequest):

    try:

        return execute_operation(request)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
