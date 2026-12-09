
from typing import Any, Literal

from pydantic import BaseModel, Field


class Condition(BaseModel):

    column: str

    operator: Literal[
        "equals",
        "not_equals",
        "greater_than",
        "less_than",
        "greater_than_or_equal",
        "less_than_or_equal",
        "contains",
        "starts_with",
        "ends_with",
        "in",
        "not_in",
        "between",
        "is_null",
        "is_not_null"
    ]

    value: Any = None


class Transformation(BaseModel):

    column: str

    action: Literal[
        "uppercase",
        "lowercase",
        "trim",
        "replace",
        "fill_missing",
        "set_value"
    ]

    value: Any = None

    replacement: Any = None


class OperationRequest(BaseModel):

    dataset_id: str

    operation: Literal[
        "filter",
        "transform",
        "filter_and_transform"
    ]

    conditions: list[Condition] = Field(
        default_factory=list
    )

    logic: Literal["AND", "OR"] = "AND"

    transformations: list[Transformation] = Field(
        default_factory=list
    )
