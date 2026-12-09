
from typing import Literal

from pydantic import BaseModel, Field, ConfigDict

from backend.app.schemas.operation_schema import (
    Condition,
    Transformation
)


class ChatRequest(BaseModel):

    dataset_id: str

    lookup_dataset_id: str | None = None

    message: str = Field(
        min_length=1,
        max_length=4000
    )


class LookupPlan(BaseModel):

    source_key: str

    lookup_key: str

    return_columns: list[str] = Field(
        min_length=1
    )

    join_type: Literal["left", "inner"] = "left"


class AgentPlan(BaseModel):

    model_config = ConfigDict(extra="forbid")

    operation: Literal[
        "filter",
        "transform",
        "filter_and_transform",
        "lookup",
        "clarification_required",
        "unsupported"
    ]

    conditions: list[Condition] = Field(
        default_factory=list
    )

    logic: Literal["AND", "OR"] = "AND"

    transformations: list[Transformation] = Field(
        default_factory=list
    )

    lookup: LookupPlan | None = None

    explanation: str
