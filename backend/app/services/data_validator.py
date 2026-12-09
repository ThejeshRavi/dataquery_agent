
import pandas as pd


RECORD_ID = "_record_id"


def profile_dataset(df: pd.DataFrame) -> dict:

    # Exclude internal record identifier
    data = df.drop(
        columns=[RECORD_ID],
        errors="ignore"
    )

    # Calculate initial dataset counts
    total_rows = len(data)
    total_columns = len(data.columns)

    total_cells = total_rows * total_columns

    # Identify missing values
    missing_cells = int(
        data.isna().sum().sum()
    )

    # Identify duplicate records
    duplicate_rows = int(
        data.duplicated().sum()
    )

    # Count records containing missing values
    rows_with_missing_values = int(
        data.isna().any(axis=1).sum()
    )

    # Calculate data completeness
    completeness = (
        (total_cells - missing_cells)
        / total_cells * 100
        if total_cells else 0
    )

    # Generate individual column profiles
    column_profiles = []

    for column in data.columns:

        series = data[column]

        column_profiles.append({
            "column_name": str(column),
            "data_type": str(series.dtype),
            "total_values": len(series),
            "missing_values": int(
                series.isna().sum()
            ),
            "unique_values": int(
                series.nunique(dropna=True)
            ),
            "completeness_percentage": round(
                series.notna().mean() * 100, 2
            ) if len(series) else 0
        })

    # Return dataset validation report
    return {
        "initial_record_count": total_rows,
        "total_columns": total_columns,
        "total_cells": total_cells,
        "missing_cells": missing_cells,
        "duplicate_records": duplicate_rows,
        "rows_with_missing_values": rows_with_missing_values,
        "completeness_percentage": round(
            completeness, 2
        ),
        "column_profiles": column_profiles
    }
