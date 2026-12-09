
import logging

from backend.app.agents.state import AgentState

from backend.app.agents.planner import (
    create_operation_plan
)

from backend.app.schemas.operation_schema import (
    OperationRequest
)

from backend.app.schemas.lookup_schema import (
    LookupRequest
)

from backend.app.services.database_service import (
    load_dataset
)

from backend.app.services.condition_validator import (
    validate_conditions
)

from backend.app.services.operation_service import (
    execute_operation
)

from backend.app.services.lookup_service import (
    execute_lookup,
    validate_lookup
)


logger = logging.getLogger(__name__)


def planning_node(state: AgentState):

    try:

        plan = create_operation_plan(
            state["dataset_id"],
            state["message"],
            state.get("lookup_dataset_id")
        )

        if plan.operation in {
            "clarification_required",
            "unsupported"
        }:
            return {
                "plan": plan,
                "status": plan.operation
            }

        return {
            "plan": plan,
            "status": "planned"
        }

    except Exception:

        logger.exception("Agent planning failed")

        return {
            "status": "failed",
            "error": "Unable to generate a valid plan."
        }


def validation_node(state: AgentState):

    try:

        plan = state["plan"]

        source = load_dataset(
            state["dataset_id"]
        )

        if plan.operation == "lookup":

            lookup_id = state.get(
                "lookup_dataset_id"
            )

            if not lookup_id or not plan.lookup:
                raise ValueError(
                    "Lookup dataset or plan missing."
                )

            if plan.conditions or plan.transformations:
                raise ValueError(
                    "Combined lookup operations "
                    "are not supported."
                )

            request = LookupRequest(
                source_dataset_id=state["dataset_id"],
                lookup_dataset_id=lookup_id,
                **plan.lookup.model_dump()
            )

            reference = load_dataset(lookup_id)

            validate_lookup(
                source,
                reference,
                request
            )

        else:

            if plan.lookup is not None:
                raise ValueError(
                    "Unexpected lookup instructions."
                )

            request = OperationRequest(
                dataset_id=state["dataset_id"],
                operation=plan.operation,
                conditions=plan.conditions,
                logic=plan.logic,
                transformations=plan.transformations
            )

            if plan.operation == "filter":

                if not plan.conditions:
                    raise ValueError(
                        "Filter conditions are required."
                    )

                if plan.transformations:
                    raise ValueError(
                        "Unexpected transformations."
                    )

            if plan.operation == "transform":

                if not plan.transformations:
                    raise ValueError(
                        "Transformations are required."
                    )

                if plan.conditions:
                    raise ValueError(
                        "Unexpected filter conditions."
                    )

            if plan.operation == "filter_and_transform":

                if not plan.conditions or not plan.transformations:
                    raise ValueError(
                        "Conditions and transformations "
                        "are required."
                    )

            validate_conditions(
                source,
                plan.conditions
            )

            for transformation in plan.transformations:

                column = transformation.column

                if column == "_record_id":
                    raise ValueError(
                        "Internal record ID is protected."
                    )

                if column not in source.columns:
                    raise ValueError(
                        f"Unknown column: {column}"
                    )

        return {
            "validated_request": request,
            "status": "validated"
        }

    except ValueError as exc:

        return {
            "status": "failed",
            "error": str(exc)
        }

    except Exception:

        logger.exception("Agent validation failed")

        return {
            "status": "failed",
            "error": "Operation validation failed."
        }



def execution_node(state: AgentState):

    try:

        request = state["validated_request"]

        persist = state.get("persist", False)

        if state["plan"].operation == "lookup":

            if persist:

                result = execute_lookup(
                    request,
                    persist=True,
                    user_message=state["message"]
                )

            else:

                result = execute_lookup(request)

        else:

            if persist:

                result = execute_operation(
                    request,
                    persist=True,
                    user_message=state["message"]
                )

            else:

                result = execute_operation(request)

        return {
            "result": result,
            "status": "executed"
        }

    except ValueError as exc:

        return {
            "status": "failed",
            "error": str(exc)
        }

    except Exception:

        logger.exception("Agent execution failed")

        return {
            "status": "failed",
            "error": "Operation execution failed."
        }




def reconciliation_node(state: AgentState):

    result = state["result"]

    verification = result.get(
        "verification", {}
    )

    if state["plan"].operation == "lookup":

        verification_passed = (
            verification.get(
                "record_ids_verified", False
            )
            and verification.get(
                "lookup_values_verified", False
            )
        )

    else:

        verification_passed = verification.get(
            "verification_passed", False
        )

    if not verification_passed:

        return {
            "status": "failed",
            "error": "Independent verification failed."
        }

    reconciliation = result.get(
        "reconciliation", {}
    )

    if not reconciliation.get(
        "reconciliation_passed", False
    ):

        return {
            "status": "failed",
            "error": "Record reconciliation failed."
        }

    return {
        "status": "success"
    }
