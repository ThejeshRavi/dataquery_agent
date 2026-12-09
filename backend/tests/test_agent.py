
import pandas as pd

from backend.app.agents.graph import agent

from backend.app.schemas.chat_schema import AgentPlan

from backend.app.services.operation_service import (
    process_operation
)


def sample_data():

    return pd.DataFrame({
        "_record_id": [1, 2, 3],
        "region": ["East", "West", "East"],
        "revenue": [10000, 5000, 7000]
    })


def test_filter_agent(monkeypatch):

    plan = AgentPlan(
        operation="filter",
        conditions=[
            {
                "column": "region",
                "operator": "equals",
                "value": "East"
            },
            {
                "column": "revenue",
                "operator": "greater_than",
                "value": 8000
            }
        ],
        explanation="Filter East sales above 8000."
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.create_operation_plan",
        lambda *args: plan
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.load_dataset",
        lambda *args: sample_data()
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.execute_operation",
        lambda request: process_operation(
            sample_data(), request
        )
    )

    result = agent.invoke({
        "dataset_id": "test",
        "message": "Retrieve East sales above 8000"
    })

    assert result["status"] == "success"

    report = result["result"]["reconciliation"]

    assert report["initial_record_count"] == 3
    assert report["output_record_count"] == 1
    assert report["modified_record_count"] == 0
    assert report["reconciliation_passed"] is True


def test_invalid_column(monkeypatch):

    plan = AgentPlan(
        operation="filter",
        conditions=[
            {
                "column": "invalid_column",
                "operator": "equals",
                "value": "East"
            }
        ],
        explanation="Invalid filter."
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.create_operation_plan",
        lambda *args: plan
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.load_dataset",
        lambda *args: sample_data()
    )

    result = agent.invoke({
        "dataset_id": "test",
        "message": "Filter invalid column"
    })

    assert result["status"] == "failed"
    assert "result" not in result


def test_clarification(monkeypatch):

    plan = AgentPlan(
        operation="clarification_required",
        explanation="Which column should be filtered?"
    )

    monkeypatch.setattr(
        "backend.app.agents.nodes.create_operation_plan",
        lambda *args: plan
    )

    result = agent.invoke({
        "dataset_id": "test",
        "message": "Retrieve some records"
    })

    assert result["status"] == "clarification_required"
    assert "result" not in result
