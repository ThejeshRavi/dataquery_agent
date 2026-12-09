
import pandas as pd

from backend.app.schemas.operation_schema import Condition

from backend.app.services.condition_validator import (
    validate_conditions
)


def build_condition_mask(
    df: pd.DataFrame,
    condition: Condition
) -> pd.Series:

    series = df[condition.column]

    operator = condition.operator

    value = condition.value

    if operator == "equals":

        mask = series == value

    elif operator == "not_equals":

        mask = series != value

    elif operator == "greater_than":

        mask = series > value

    elif operator == "less_than":

        mask = series < value

    elif operator == "greater_than_or_equal":

        mask = series >= value

    elif operator == "less_than_or_equal":

        mask = series <= value

    elif operator == "contains":

        mask = series.astype("string").str.contains(
            value,
            regex=False,
            na=False
        )

    elif operator == "starts_with":

        mask = series.astype("string").str.startswith(
            value,
            na=False
        )

    elif operator == "ends_with":

        mask = series.astype("string").str.endswith(
            value,
            na=False
        )

    elif operator == "in":

        mask = series.isin(value)

    elif operator == "not_in":

        mask = ~series.isin(value)

    elif operator == "between":

        mask = series.between(
            value[0],
            value[1],
            inclusive="both"
        )

    elif operator == "is_null":

        return series.isna()

    elif operator == "is_not_null":

        return series.notna()

    else:

        raise ValueError(
            f"Unsupported operator: {operator}"
        )

    # Missing values do not satisfy ordinary comparisons.
    return mask.fillna(False) & series.notna()


def filter_dataset(
    df: pd.DataFrame,
    conditions: list[Condition],
    logic: str = "AND"
) -> pd.DataFrame:

    if logic not in {"AND", "OR"}:
        raise ValueError("Unsupported condition logic.")

    if not conditions:

        return df.copy()

    validate_conditions(
        df,
        conditions
    )

    masks = [
        build_condition_mask(df, condition)
        for condition in conditions
    ]

    final_mask = masks[0].copy()

    for mask in masks[1:]:

        if logic == "AND":

            final_mask = final_mask & mask

        else:

            final_mask = final_mask | mask

    return df.loc[final_mask].copy()
