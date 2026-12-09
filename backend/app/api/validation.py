
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.app.services.database_service import (
    load_dataset
)

from backend.app.services.data_validator import (
    profile_dataset
)

from backend.app.services.reconciliation_service import (
    reconcile_datasets
)


router = APIRouter(
    prefix="/api",
    tags=["Data Validation"]
)


class ReconciliationRequest(BaseModel):

    original_dataset_id: str

    output_dataset_id: str


@router.get("/datasets/{dataset_id}/profile")
def get_data_profile(dataset_id: str):

    try:

        df = load_dataset(dataset_id)

        return {
            "status": "success",
            "dataset_id": dataset_id,
            "profile": profile_dataset(df)
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/reconcile")
def reconcile_data(request: ReconciliationRequest):

    try:

        before = load_dataset(
            request.original_dataset_id
        )

        after = load_dataset(
            request.output_dataset_id
        )

        if (
            request.original_dataset_id
            != request.output_dataset_id
        ):
            raise ValueError(
                "Cross-dataset reconciliation requires "
                "verified record lineage. Not yet supported."
            )

        return {
            "status": "success",
            "reconciliation": reconcile_datasets(
                before,
                after
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
