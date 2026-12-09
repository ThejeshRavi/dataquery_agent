
import pandas as pd


RECORD_ID = "_record_id"


# Convert values into comparable Python values
def normalize_value(value):

    if pd.isna(value):
        return None

    if isinstance(value, pd.Timestamp):
        return value.isoformat()

    if hasattr(value, "item"):
        return value.item()

    return value


# Validate internal record identifiers
def validate_record_ids(df: pd.DataFrame):

    if RECORD_ID not in df.columns:
        raise ValueError(
            "Internal record ID is missing."
        )

    if df[RECORD_ID].isna().any():
        raise ValueError(
            "Record IDs cannot be null."
        )

    if df[RECORD_ID].duplicated().any():
        raise ValueError(
            "Record IDs must be unique."
        )


# Compare original and processed datasets
def reconcile_datasets(
    before: pd.DataFrame,
    after: pd.DataFrame
) -> dict:

    validate_record_ids(before)
    validate_record_ids(after)

    before_indexed = before.set_index(RECORD_ID)
    after_indexed = after.set_index(RECORD_ID)

    before_ids = set(before_indexed.index)
    after_ids = set(after_indexed.index)

    # Identify retained, added and excluded records
    common_ids = before_ids & after_ids
    added_ids = after_ids - before_ids
    excluded_ids = before_ids - after_ids

    # Identify common columns
    common_columns = [
        column
        for column in before_indexed.columns
        if column in after_indexed.columns
    ]

    # Identify newly added columns
    added_columns = [
        column
        for column in after_indexed.columns
        if column not in before_indexed.columns
    ]

    # Identify removed columns
    removed_columns = [
        column
        for column in before_indexed.columns
        if column not in after_indexed.columns
    ]

    modified_ids = set()
    changes = []

    # Compare retained records
    for record_id in sorted(common_ids):

        for column in common_columns:

            old_value = normalize_value(
                before_indexed.at[record_id, column]
            )

            new_value = normalize_value(
                after_indexed.at[record_id, column]
            )

            if old_value != new_value:

                modified_ids.add(record_id)

                changes.append({
                    "record_id": int(record_id),
                    "column": str(column),
                    "change_type": "value_modified",
                    "original_value": old_value,
                    "modified_value": new_value
                })

        # Track newly populated columns
        for column in added_columns:

            new_value = normalize_value(
                after_indexed.at[record_id, column]
            )

            if new_value is not None:

                modified_ids.add(record_id)

                changes.append({
                    "record_id": int(record_id),
                    "column": str(column),
                    "change_type": "value_enriched",
                    "original_value": None,
                    "modified_value": new_value
                })

    # Calculate record counts
    initial_count = len(before)
    output_count = len(after)

    modified_count = len(modified_ids)

    unchanged_count = (
        len(common_ids) - modified_count
    )

    # Verify record count reconciliation
    expected_output_count = (
        initial_count
        - len(excluded_ids)
        + len(added_ids)
    )

    reconciliation_passed = (
        output_count == expected_output_count
        and len(common_ids) ==
        modified_count + unchanged_count
    )

    # Generate reconciliation report
    return {
        "initial_record_count": initial_count,
        "output_record_count": output_count,
        "retained_record_count": len(common_ids),
        "excluded_record_count": len(excluded_ids),
        "added_record_count": len(added_ids),
        "modified_record_count": modified_count,
        "unchanged_record_count": unchanged_count,
        "modified_cell_count": len(changes),

        "added_columns": added_columns,
        "removed_columns": removed_columns,

        "modified_record_ids": [
            int(i) for i in sorted(modified_ids)
        ],

        "excluded_record_ids": [
            int(i) for i in sorted(excluded_ids)
        ],

        "added_record_ids": [
            int(i) for i in sorted(added_ids)
        ],

        "reconciliation_passed": reconciliation_passed,
        "changes": changes
    }
