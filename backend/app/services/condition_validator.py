
import pandas as pd

from backend.app.schemas.operation_schema import Condition


class ConditionValidationError(ValueError):
    pass


NUMERIC_OPERATORS = {
    "greater_than",
    "less_than",
    "greater_than_or_equal",
    "less_than_or_equal",
    "between"
}

TEXT_OPERATORS = {
    "contains",
    "starts_with",
    "ends_with"
}


def validate_condition(
    df: pd.DataFrame,
    condition: Condition
):

    column = condition.column
    operator = condition.operator
    value = condition.value

    if column == "_record_id":
        raise ConditionValidationError(
            "Internal record IDs cannot be filtered directly."
        )

    if column not in df.columns:
        raise ConditionValidationError(
            f"Column '{column}' does not exist."
        )

    series = df[column]

    if operator in {"is_null", "is_not_null"}:
        return

    if value is None:
        raise ConditionValidationError(
            f"Operator '{operator}' requires a value."
        )

    if operator in {"in", "not_in", "between"}:

        if not isinstance(value, list):
            raise ConditionValidationError(
                f"Operator '{operator}' requires a list."
            )

        if not value:
            raise ConditionValidationError(
                "The value list cannot be empty."
            )

        if operator == "between" and len(value) != 2:
            raise ConditionValidationError(
                "Between requires exactly two values."
            )

        values = value

    else:

        if isinstance(value, (list, dict)):
            raise ConditionValidationError(
                "A scalar value is required."
            )

        values = [value]

    is_numeric = (
        pd.api.types.is_numeric_dtype(series)
        and not pd.api.types.is_bool_dtype(series)
    )

    is_boolean = pd.api.types.is_bool_dtype(series)

    is_text = (
        pd.api.types.is_string_dtype(series)
        or pd.api.types.is_object_dtype(series)
    )

    if operator in NUMERIC_OPERATORS and not is_numeric:
        raise ConditionValidationError(
            f"Column '{column}' must be numeric "
            f"for operator '{operator}'."
        )

    if operator in TEXT_OPERATORS:

        if not is_text or not isinstance(value, str):
            raise ConditionValidationError(
                f"Operator '{operator}' requires text."
            )

    if is_numeric:

        for item in values:

            if (
                isinstance(item, bool)
                or not isinstance(item, (int, float))
            ):
                raise ConditionValidationError(
                    f"Column '{column}' requires numeric values."
                )

    elif is_boolean:

        if not all(isinstance(item, bool) for item in values):
            raise ConditionValidationError(
                f"Column '{column}' requires Boolean values."
            )

    elif is_text:

        if not all(isinstance(item, str) for item in values):
            raise ConditionValidationError(
                f"Column '{column}' requires text values."
            )

    else:

        raise ConditionValidationError(
            f"Unsupported filter data type: {series.dtype}"
        )

    if operator == "between" and value[0] > value[1]:
        raise ConditionValidationError(
            "The lower boundary cannot exceed the upper boundary."
        )


def validate_conditions(
    df: pd.DataFrame,
    conditions: list[Condition]
):

    for condition in conditions:

        validate_condition(
            df,
            condition
        )
