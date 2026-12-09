
import duckdb

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from backend.app.services.query_service import (
    execute_query
)

from backend.app.services.sql_validator import (
    SQLValidationError
)


router = APIRouter(
    prefix="/api",
    tags=["SQL Query"]
)


class QueryRequest(BaseModel):

    dataset_id: str

    sql: str = Field(
        min_length=1,
        max_length=10000
    )


@router.post("/query")
def run_query(request: QueryRequest):

    try:

        return {
            "status": "success",
            **execute_query(
                dataset_id=request.dataset_id,
                sql=request.sql
            )
        }

    except SQLValidationError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except duckdb.Error:

        raise HTTPException(
            status_code=422,
            detail="Unable to execute the SQL query."
        )
