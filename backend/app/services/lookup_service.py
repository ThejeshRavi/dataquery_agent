
import json

import pandas as pd

from backend.app.schemas.lookup_schema import LookupRequest

from backend.app.services.database_service import load_dataset

from backend.app.services.data_validator import profile_dataset

from backend.app.services.reconciliation_service import (
    reconcile_datasets,
    validate_record_ids
)

from backend.app.services.persistence_service import (
    persist_operation
)


MAX_PREVIEW_ROWS = 1000


def validate_lookup(
    source: pd.DataFrame,
    lookup: pd.DataFrame,
    request: LookupRequest
):

    validate_record_ids(source)

    if request.source_key not in source.columns:
        raise ValueError(
            f"Source column '{request.source_key}' does not exist."
        )

    if request.lookup_key not in lookup.columns:
        raise ValueError(
            f"Lookup column '{request.lookup_key}' does not exist."
        )

    if "_record_id" in [
        request.source_key,
        request.lookup_key,
        *request.return_columns
    ]:
        raise ValueError(
            "Internal record IDs cannot be used for lookups."
        )

    if len(set(request.return_columns)) != len(
        request.return_columns
    ):
        raise ValueError(
            "Duplicate return columns are not allowed."
        )

    for column in request.return_columns:

        if column not in lookup.columns:
            raise ValueError(
                f"Lookup column '{column}' does not exist."
            )

        if column in source.columns:
            raise ValueError(
                f"Column '{column}' already exists "
                "in the source dataset."
            )

        if column == request.lookup_key:
            raise ValueError(
                "The lookup key cannot be a return column."
            )

    if lookup[request.lookup_key].isna().any():
        raise ValueError(
            "Lookup key contains missing values."
        )

    if lookup[request.lookup_key].duplicated().any():
        raise ValueError(
            "Lookup key contains duplicate values. "
            "The lookup relationship is ambiguous."
        )

    source_dtype = source[request.source_key].dtype
    lookup_dtype = lookup[request.lookup_key].dtype

    if not pd.api.types.is_dtype_equal(
        source_dtype,
        lookup_dtype
    ):
        raise ValueError(
            f"Incompatible lookup key types: "
            f"{source_dtype} and {lookup_dtype}."
        )


def process_lookup(
    source,
    lookup,
    request,
    persist=False,
    user_message=None
):

    validate_lookup(source, lookup, request)

    initial_profile = profile_dataset(source)

    # Identify matching source records

    matched_mask = (
        source[request.source_key].notna()
        & source[request.source_key].isin(
            lookup[request.lookup_key]
        )
    )

    matched_count = int(matched_mask.sum())
    unmatched_count = len(source) - matched_count

    matched_ids = source.loc[
        matched_mask,
        "_record_id"
    ].tolist()

    unmatched_ids = source.loc[
        ~matched_mask,
        "_record_id"
    ].tolist()

    # Select requested lookup columns

    lookup_data = lookup[
        [
            request.lookup_key,
            *request.return_columns
        ]
    ].copy()

    # Avoid column collisions

    temporary_key = "__lookup_key__"

    while (
        temporary_key in source.columns
        or temporary_key in lookup_data.columns
    ):
        temporary_key += "_"

    lookup_data = lookup_data.rename(
        columns={
            request.lookup_key: temporary_key
        }
    )

    # Execute many-to-one lookup

    output = source.merge(
        lookup_data,
        how=request.join_type,
        left_on=request.source_key,
        right_on=temporary_key,
        validate="many_to_one",
        sort=False
    )

    output = output.drop(
        columns=[temporary_key]
    )

    output = output.sort_values(
        "_record_id"
    ).reset_index(drop=True)

    # Verify record identity

    validate_record_ids(output)

    expected_ids = (
        set(source["_record_id"])
        if request.join_type == "left"
        else set(matched_ids)
    )

    actual_ids = set(output["_record_id"])

    if actual_ids != expected_ids:
        raise RuntimeError(
            "Lookup output record verification failed."
        )

    # Verify original source values remain unchanged

    source_indexed = source.set_index("_record_id")
    output_indexed = output.set_index("_record_id")

    for column in source_indexed.columns:

        expected = source_indexed.loc[
            output_indexed.index, column
        ]

        actual = output_indexed[column]

        equal_values = (
            actual.eq(expected).fillna(False)
            | (actual.isna() & expected.isna())
        )

        if not equal_values.all():
            raise RuntimeError(
                f"Unexpected modification of source column "
                f"'{column}'."
            )

    # Verify lookup values

    reference = lookup.set_index(
        request.lookup_key
    )

    for column in request.return_columns:

        expected = output[
            request.source_key
        ].map(reference[column])

        actual = output[column]

        equal_values = (
            actual.eq(expected).fillna(False)
            | (actual.isna() & expected.isna())
        )

        if not equal_values.all():
            raise RuntimeError(
                f"Lookup verification failed "
                f"for column '{column}'."
            )

    # Reconcile records

    reconciliation = reconcile_datasets(
        source,
        output
    )

    if not reconciliation["reconciliation_passed"]:
        raise RuntimeError(
            "Lookup reconciliation failed."
        )

    reconciliation["matched_record_count"] = (
        matched_count
    )

    reconciliation["unmatched_record_count"] = (
        unmatched_count
    )

    reconciliation["matched_record_ids"] = [
        int(i) for i in matched_ids
    ]

    reconciliation["unmatched_record_ids"] = [
        int(i) for i in unmatched_ids
    ]

    final_profile = profile_dataset(output)

    # Generate preview

    preview = output.head(MAX_PREVIEW_ROWS)

    records = json.loads(
        preview.to_json(
            orient="records",
            date_format="iso"
        )
    )

    # Build result dictionary

    result = {
        "status": "success",
        "operation": "lookup",
        "source_dataset_id": request.source_dataset_id,
        "lookup_dataset_id": request.lookup_dataset_id,
        "join_type": request.join_type,
        "initial_profile": initial_profile,
        "output_profile": final_profile,
        "reconciliation": reconciliation,
        "verification": {
            "record_ids_verified": True,
            "lookup_values_verified": True,
            "source_values_verified": True,
            "verification_passed": True
        },
        "columns": output.columns.tolist(),
        "preview_record_count": len(records),
        "preview_truncated": (
            len(output) > MAX_PREVIEW_ROWS
        ),
        "records": records
    }

    # Persist output and audit history

    if persist:

        persistence = persist_operation(
            output=output,
            source_dataset_id=request.source_dataset_id,
            lookup_dataset_id=request.lookup_dataset_id,
            operation_type="lookup",
            result=result,
            operation_plan=request.model_dump(),
            user_message=user_message
        )

        result.update(persistence)

    return result


def execute_lookup(
    request,
    persist=False,
    user_message=None
):

    source = load_dataset(
        request.source_dataset_id
    )

    lookup = load_dataset(
        request.lookup_dataset_id
    )

    return process_lookup(
        source,
        lookup,
        request,
        persist=persist,
        user_message=user_message
    )
