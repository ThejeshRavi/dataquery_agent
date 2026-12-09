
import pandas as pd

from backend.app.schemas.operation_schema import (
    Transformation
)


def validate_value(series, value):

    if value is None:
        raise ValueError("A non-null value is required.")

    if pd.api.types.is_bool_dtype(series):

        if not isinstance(value, bool):
            raise ValueError("A Boolean value is required.")

    elif pd.api.types.is_integer_dtype(series):

        if isinstance(value, bool) or not isinstance(value, int):
            raise ValueError("An integer value is required.")

    elif pd.api.types.is_numeric_dtype(series):

        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
        ):
            raise ValueError("A numeric value is required.")

    elif (
        pd.api.types.is_string_dtype(series)
        or pd.api.types.is_object_dtype(series)
    ):

        if not isinstance(value, str):
            raise ValueError("A text value is required.")

    else:

        raise ValueError(
            f"Unsupported transformation type: {series.dtype}"
        )


def transform_dataset(
    df: pd.DataFrame,
    transformations: list[Transformation]
) -> pd.DataFrame:

    output = df.copy()

    for transformation in transformations:

        column = transformation.column

        action = transformation.action

        value = transformation.value

        replacement = transformation.replacement

        if column not in output.columns:

            raise ValueError(
                f"Column '{column}' does not exist."
            )

        if column == "_record_id":

            raise ValueError(
                "Internal record IDs cannot be modified."
            )

        series = output[column]

        if action in {
            "uppercase",
            "lowercase",
            "trim"
        }:

            if not (
                pd.api.types.is_string_dtype(series)
                or pd.api.types.is_object_dtype(series)
            ):

                raise ValueError(
                    f"Column '{column}' must contain text."
                )

            if not series.dropna().map(
                lambda item: isinstance(item, str)
            ).all():

                raise ValueError(
                    f"Column '{column}' contains non-text values."
                )

            text = series.astype("string")

            if action == "uppercase":

                output[column] = text.str.upper()

            elif action == "lowercase":

                output[column] = text.str.lower()

            elif action == "trim":

                output[column] = text.str.strip()

        elif action == "replace":

            validate_value(series, value)
            validate_value(series, replacement)

            output[column] = series.replace(
                value,
                replacement
            )

        elif action == "fill_missing":

            validate_value(series, value)

            output[column] = series.fillna(value)

        elif action == "set_value":

            validate_value(series, value)

            output[column] = value

        else:

            raise ValueError(
                f"Unsupported transformation: {action}"
            )

    return output
