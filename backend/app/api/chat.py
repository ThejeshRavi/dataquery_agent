
from fastapi import APIRouter

from backend.app.schemas.chat_schema import (
    ChatRequest
)

from backend.app.agents.graph import agent


router = APIRouter(
    prefix="/api",
    tags=["AI Agent"]
)


@router.post("/chat")
def chat(request: ChatRequest):

    response = agent.invoke(
        {
            "dataset_id": request.dataset_id,
            "lookup_dataset_id": request.lookup_dataset_id,
            "message": request.message,
            "persist": True
        }
    )

    plan = response.get("plan")

    return {
        "status": response.get("status"),
        "message": request.message,
        "plan": (
            plan.model_dump()
            if plan
            else None
        ),
        "result": (
            response.get("result")
            if response.get("status") == "success"
            else None
        ),
        "error": response.get("error")
    }
