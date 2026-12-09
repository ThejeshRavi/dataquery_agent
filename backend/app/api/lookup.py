
from fastapi import APIRouter, HTTPException

from backend.app.schemas.lookup_schema import (
    LookupRequest
)

from backend.app.services.lookup_service import (
    execute_lookup
)


router = APIRouter(
    prefix="/api",
    tags=["Data Lookup"]
)


@router.post("/lookup")
def run_lookup(request: LookupRequest):

    try:

        return execute_lookup(request)

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:

        raise HTTPException(
            status_code=500,
            detail="Lookup verification failed."
        )
