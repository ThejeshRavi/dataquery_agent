
import json

from backend.app.schemas.operation_schema import (
    OperationRequest
)

from backend.app.services.database_service import (
    load_dataset
)

from backend.app.services.data_validator import (
    profile_dataset
)

from backend.app.services.retrieval_service import (
    filter_dataset
)

from backend.app.services.transformation_service import (
    transform_dataset
)

from backend.app.services.reconciliation_service import (
    reconcile_datasets
)

from backend.app.services.verification_service import (
    verify_operation
)

from backend.app.services.persistence_service import (
    persist_operation
)


MAX_PREVIEW_ROWS = 1000


def process_operation(
    original,
    request: OperationRequest,
    persist=False,
    user_message=None
):

    if "_record_id" not in original.columns:
        raise ValueError(
            "Dataset has no internal record IDs. "
            "Please re-upload the dataset."
        )

    # Validate operation requirements

    if request.operation == "filter":

        if not request.conditions:
            raise ValueError(
                "Filter conditions are required."
            )

        if request.transformations:
            raise ValueError(
                "Unexpected transformations."
            )

    elif request.operation == "transform":

        if not request.transformations:
            raise ValueError(
                "Transformations are required."
            )

        if request.conditions:
            raise ValueError(
                "Unexpected filter conditions."
            )

    elif request.operation == "filter_and_transform":

        if not request.conditions or not request.transformations:
            raise ValueError(
                "Conditions and transformations are required."
            )

    # Profile original dataset

    initial_profile = profile_dataset(original)

    output = original.copy(deep=True)

    matched_count = None
    unmatched_count = None

    # Execute filtering

    if request.operation in {
        "filter",
        "filter_and_transform"
    }:

        output = filter_dataset(
            output,
            request.conditions,
            request.logic
        )

        matched_count = len(output)

        unmatched_count = (
            len(original) - matched_count
        )

    # Execute transformations

    if request.operation in {
        "transform",
        "filter_and_transform"
    }:

        output = transform_dataset(
            output,
            request.transformations
        )

    # Independent verification

    verification = verify_operation(
        original,
        output,
        request
    )

    if not verification["verification_passed"]:
        raise RuntimeError(
            "Independent output verification failed."
        )

    # Reconcile original and output datasets

    reconciliation = reconcile_datasets(
        original,
        output
    )

    if not reconciliation["reconciliation_passed"]:
        raise RuntimeError(
            "Record reconciliation failed."
        )

    reconciliation["matched_record_count"] = (
        matched_count
    )

    reconciliation["unmatched_record_count"] = (
        unmatched_count
    )

    # Profile output dataset

    final_profile = profile_dataset(output)

    records = json.loads(
        output.head(MAX_PREVIEW_ROWS).to_json(
            orient="records",
            date_format="iso"
        )
    )

    # Build response without returning yet

    result = {
        "status": "success",
        "dataset_id": request.dataset_id,
        "operation": request.operation,
        "initial_profile": initial_profile,
        "output_profile": final_profile,
        "verification": verification,
        "reconciliation": reconciliation,
        "columns": output.columns.tolist(),
        "preview_record_count": len(records),
        "preview_truncated": (
            len(output) > MAX_PREVIEW_ROWS
        ),
        "records": records
    }

    # Persist complete output and audit history

    if persist:

        persistence = persist_operation(
            output=output,
            source_dataset_id=request.dataset_id,
            operation_type=request.operation,
            result=result,
            operation_plan=request.model_dump(),
            user_message=user_message
        )

        result.update(persistence)

    # Return only after persistence completes

    return result


def execute_operation(
    request,
    persist=False,
    user_message=None
):

    original = load_dataset(
        request.dataset_id
    )

    return process_operation(
        original,
        request,
        persist=persist,
        user_message=user_message
    )
