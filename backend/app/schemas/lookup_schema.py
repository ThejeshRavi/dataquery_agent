
from typing import Literal

from pydantic import BaseModel, Field


class LookupRequest(BaseModel):

    source_dataset_id: str

    lookup_dataset_id: str

    source_key: str

    lookup_key: str

    return_columns: list[str] = Field(
        min_length=1
    )

    join_type: Literal["left", "inner"] = "left"
