
from fastapi import APIRouter, HTTPException

from backend.app.services.database_service import (
    list_datasets,
    get_dataset_schema
)


router = APIRouter(
    prefix="/api/datasets",
    tags=["Datasets"]
)


@router.get("")
def get_datasets():

    datasets = list_datasets()

    return {
        "total_datasets": len(datasets),
        "datasets": datasets
    }


@router.get("/{dataset_id}/schema")
def get_schema(dataset_id: str):

    try:

        return get_dataset_schema(dataset_id)

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
