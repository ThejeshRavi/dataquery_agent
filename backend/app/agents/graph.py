
from langgraph.graph import (
    StateGraph,
    START,
    END
)

from backend.app.agents.state import AgentState

from backend.app.agents.nodes import (
    planning_node,
    validation_node,
    execution_node,
    reconciliation_node
)


def after_planning(state):

    if state["status"] == "planned":
        return "validate"

    return END


def after_validation(state):

    if state["status"] == "validated":
        return "execute"

    return END


def after_execution(state):

    if state["status"] == "executed":
        return "reconcile"

    return END


def build_agent():

    workflow = StateGraph(AgentState)

    workflow.add_node(
        "plan", planning_node
    )

    workflow.add_node(
        "validate", validation_node
    )

    workflow.add_node(
        "execute", execution_node
    )

    workflow.add_node(
        "reconcile", reconciliation_node
    )

    workflow.add_edge(
        START, "plan"
    )

    workflow.add_conditional_edges(
        "plan",
        after_planning,
        {
            "validate": "validate",
            END: END
        }
    )

    workflow.add_conditional_edges(
        "validate",
        after_validation,
        {
            "execute": "execute",
            END: END
        }
    )

    workflow.add_conditional_edges(
        "execute",
        after_execution,
        {
            "reconcile": "reconcile",
            END: END
        }
    )

    workflow.add_edge(
        "reconcile", END
    )

    return workflow.compile()


agent = build_agent()
