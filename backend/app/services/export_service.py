
from io import BytesIO

from backend.app.services.database_service import (
    load_dataset
)


def sanitize_spreadsheet_value(value):

    if isinstance(value, str):

        if value.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or value.startswith(("\t", "\r", "\n")):

            return "'" + value

    return value


def export_dataset(
    dataset_id,
    file_format,
    include_record_id=False
):

    df = load_dataset(dataset_id)

    if not include_record_id:

        df = df.drop(
            columns=["_record_id"],
            errors="ignore"
        )

    df = df.map(sanitize_spreadsheet_value)

    df.columns = [
        sanitize_spreadsheet_value(str(column))
        for column in df.columns
    ]

    if file_format == "csv":

        content = df.to_csv(
            index=False
        ).encode("utf-8-sig")

        return {
            "content": content,
            "filename": f"dataset_{dataset_id[:8]}.csv",
            "media_type": "text/csv"
        }

    if file_format == "xlsx":

        if len(df) > 1048575:

            raise ValueError(
                "Dataset exceeds Excel row limit."
            )

        if len(df.columns) > 16384:

            raise ValueError(
                "Dataset exceeds Excel column limit."
            )

        buffer = BytesIO()

        df.to_excel(
            buffer,
            index=False,
            engine="openpyxl"
        )

        return {
            "content": buffer.getvalue(),
            "filename": f"dataset_{dataset_id[:8]}.xlsx",
            "media_type": (
                "application/vnd.openxmlformats-"
                "officedocument.spreadsheetml.sheet"
            )
        }

    raise ValueError("Unsupported export format.")
