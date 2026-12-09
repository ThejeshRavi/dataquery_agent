
import pandas as pd


RECORD_ID = "_record_id"


def evaluate_condition(row, condition):

    value = row[condition.column]
    target = condition.value
    operator = condition.operator

    if operator == "is_null":
        return bool(pd.isna(value))

    if operator == "is_not_null":
        return bool(pd.notna(value))

    if pd.isna(value):
        return False

    if operator == "equals":
        return value == target

    if operator == "not_equals":
        return value != target

    if operator == "greater_than":
        return value > target

    if operator == "less_than":
        return value < target

    if operator == "greater_than_or_equal":
        return value >= target

    if operator == "less_than_or_equal":
        return value <= target

    if operator == "contains":
        return target in str(value)

    if operator == "starts_with":
        return str(value).startswith(target)

    if operator == "ends_with":
        return str(value).endswith(target)

    if operator == "in":
        return value in target

    if operator == "not_in":
        return value not in target

    if operator == "between":
        return target[0] <= value <= target[1]

    raise ValueError(
        f"Unsupported verification operator: {operator}"
    )


def get_expected_record_ids(
    original,
    conditions,
    logic="AND"
):

    if logic not in {"AND", "OR"}:
        raise ValueError("Invalid condition logic.")

    expected_ids = set()

    for row in original.to_dict(orient="records"):

        evaluations = [
            evaluate_condition(row, condition)
            for condition in conditions
        ]

        if not conditions:
            matched = True

        elif logic == "AND":
            matched = all(evaluations)

        else:
            matched = any(evaluations)

        if matched:
            expected_ids.add(row[RECORD_ID])

    return expected_ids


def verify_operation(original, output, request):

    from backend.app.services.reconciliation_service import (
        validate_record_ids
    )

    validate_record_ids(original)
    validate_record_ids(output)

    if request.operation in {
        "filter",
        "filter_and_transform"
    }:

        expected_ids = get_expected_record_ids(
            original,
            request.conditions,
            request.logic
        )

    else:

        expected_ids = set(original[RECORD_ID])

    actual_ids = set(output[RECORD_ID])

    missing_ids = expected_ids - actual_ids
    unexpected_ids = actual_ids - expected_ids

    record_count_verified = (
        len(output) == len(expected_ids)
    )

    record_ids_verified = (
        not missing_ids and not unexpected_ids
    )

    schema_verified = (
        list(original.columns) ==
        list(output.columns)
    )

    allowed_columns = {
        transformation.column
        for transformation in request.transformations
    }

    original_indexed = original.set_index(RECORD_ID)
    output_indexed = output.set_index(RECORD_ID)

    common_ids = (
        set(original_indexed.index) &
        set(output_indexed.index)
    )

    unauthorized_changes = []

    common_columns = [
        column
        for column in original_indexed.columns
        if column in output_indexed.columns
    ]

    for record_id in common_ids:

        for column in common_columns:

            if column in allowed_columns:
                continue

            before = original_indexed.at[
                record_id, column
            ]

            after = output_indexed.at[
                record_id, column
            ]

            if pd.isna(before) and pd.isna(after):
                continue

            if pd.isna(before) or pd.isna(after):
                equal = False
            else:
                equal = bool(before == after)

            if not equal:

                unauthorized_changes.append({
                    "record_id": int(record_id),
                    "column": str(column)
                })

    unauthorized_changes_verified = (
        len(unauthorized_changes) == 0
    )

    verification_passed = all([
        record_count_verified,
        record_ids_verified,
        schema_verified,
        unauthorized_changes_verified
    ])

    return {
        "verification_passed": verification_passed,
        "expected_record_count": len(expected_ids),
        "actual_record_count": len(output),
        "record_count_verified": record_count_verified,
        "record_ids_verified": record_ids_verified,
        "schema_verified": schema_verified,
        "missing_record_count": len(missing_ids),
        "unexpected_record_count": len(unexpected_ids),
        "missing_record_ids": [
            int(i) for i in sorted(missing_ids)
        ],
        "unexpected_record_ids": [
            int(i) for i in sorted(unexpected_ids)
        ],
        "unauthorized_changes_verified":
            unauthorized_changes_verified,
        "unauthorized_change_count":
            len(unauthorized_changes),
        "unauthorized_changes": unauthorized_changes,
        "transformation_values_verified": (
            None if request.transformations else True
        )
    }
