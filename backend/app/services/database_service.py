
from pathlib import Path
from uuid import uuid4, UUID
from threading import RLock

import duckdb
import pandas as pd


# Database configuration
BASE_DIR = Path(__file__).resolve().parents[3]

DATABASE_DIR = BASE_DIR / "data" / "databases"

DATABASE_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "datasets.duckdb"

DB_LOCK = RLock()

RECORD_ID = "_record_id"


# Initialize database
def initialize_database():

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH)
    ) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS dataset_registry (
                dataset_id VARCHAR PRIMARY KEY,
                filename VARCHAR NOT NULL,
                table_name VARCHAR NOT NULL,
                total_rows BIGINT,
                total_columns INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


# Save uploaded dataset
def save_dataset(
    df: pd.DataFrame,
    filename: str
) -> dict:

    dataset_id = uuid4().hex

    table_name = f"dataset_{dataset_id}"

    # Prevent conflicts with internal record ID
    if any(
        str(column).casefold() == RECORD_ID
        for column in df.columns
    ):
        raise ValueError(
            "_record_id is a reserved internal column."
        )

    # Preserve original column count
    original_column_count = len(df.columns)

    # Preserve original DataFrame
    df = df.copy()

    # Assign stable internal record identifiers
    df.insert(
        0,
        RECORD_ID,
        range(1, len(df) + 1)
    )

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH)
    ) as conn:

        conn.register("uploaded_data", df)

        conn.execute("BEGIN TRANSACTION")

        try:

            # Store dataset as a DuckDB table
            conn.execute(f"""
                CREATE TABLE "{table_name}" AS
                SELECT *
                FROM uploaded_data
            """)

            # Register dataset metadata
            conn.execute("""
                INSERT INTO dataset_registry (
                    dataset_id,
                    filename,
                    table_name,
                    total_rows,
                    total_columns
                )
                VALUES (?, ?, ?, ?, ?)
            """, [
                dataset_id,
                filename,
                table_name,
                len(df),
                original_column_count
            ])

            conn.execute("COMMIT")

        except Exception:

            conn.execute("ROLLBACK")

            raise

        finally:

            conn.unregister("uploaded_data")

    return {
        "dataset_id": dataset_id,
        "table_name": table_name,
        "filename": filename,
        "total_rows": len(df),
        "total_columns": original_column_count
    }


# List all uploaded datasets
def list_datasets() -> list:

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    ) as conn:

        result = conn.execute("""
            SELECT *
            FROM dataset_registry
            ORDER BY created_at DESC
        """).fetchdf()

    return result.to_dict(orient="records")


# Retrieve dataset schema
def get_dataset_schema(dataset_id: str) -> dict:

    try:

        dataset_id = UUID(dataset_id).hex

    except ValueError:

        raise ValueError("Invalid dataset ID.")

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    ) as conn:

        dataset = conn.execute("""
            SELECT filename, table_name
            FROM dataset_registry
            WHERE dataset_id = ?
        """, [dataset_id]).fetchone()

        if dataset is None:

            raise ValueError("Dataset not found.")

        filename, table_name = dataset

        # Validate table mapping
        expected_table = f"dataset_{dataset_id}"

        if table_name != expected_table:

            raise RuntimeError(
                "Invalid table mapping."
            )

        # Retrieve table structure
        schema = conn.execute(f"""
            DESCRIBE "{table_name}"
        """).fetchdf()

        columns = [
            {
                "name": row["column_name"],
                "data_type": row["column_type"]
            }
            for _, row in schema.iterrows()
        ]

    return {
        "dataset_id": dataset_id,
        "filename": filename,
        "table_name": table_name,
        "columns": columns
    }


# Load original dataset for validation and reconciliation
def load_dataset(dataset_id: str) -> pd.DataFrame:

    schema = get_dataset_schema(dataset_id)

    table_name = schema["table_name"]

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    ) as conn:

        df = conn.execute(f"""
            SELECT *
            FROM "{table_name}"
        """).fetchdf()

    return df
