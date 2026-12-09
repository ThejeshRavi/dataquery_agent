
from pathlib import Path
from io import BytesIO
import json

import pandas as pd


SUPPORTED_FORMATS = {
    ".csv",
    ".xlsx",
    ".json",
    ".parquet",
    ".tsv"
}


def read_file(filename: str, content: bytes) -> pd.DataFrame:

    extension = Path(filename).suffix.lower()

    if extension not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: {extension}"
        )

    buffer = BytesIO(content)

    if extension == ".csv":
        df = pd.read_csv(buffer)

    elif extension == ".xlsx":
        df = pd.read_excel(buffer, engine="openpyxl")

    elif extension == ".json":
        df = pd.read_json(buffer)

    elif extension == ".parquet":
        df = pd.read_parquet(buffer)

    elif extension == ".tsv":
        df = pd.read_csv(buffer, sep="\t")

    if df.empty:
        raise ValueError("The uploaded dataset is empty.")

    return df


def generate_metadata(df: pd.DataFrame) -> dict:

    columns = []

    for column in df.columns:
        columns.append({
            "name": str(column),
            "data_type": str(df[column].dtype),
            "missing_values": int(df[column].isna().sum()),
            "unique_values": int(df[column].nunique())
        })

    preview = json.loads(
        df.head(5).to_json(
            orient="records",
            date_format="iso"
        )
    )

    return {
        "total_rows": int(len(df)),
        "total_columns": int(len(df.columns)),
        "duplicate_rows": int(df.duplicated().sum()),
        "columns": columns,
        "preview": preview
    }
