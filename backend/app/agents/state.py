
from typing import TypedDict, Any

from backend.app.schemas.chat_schema import (
    AgentPlan
)


class AgentState(TypedDict, total=False):

    dataset_id: str

    lookup_dataset_id: str | None

    message: str

    plan: AgentPlan

    validated_request: Any

    result: dict

    error: str

    status: str
    persist: bool
