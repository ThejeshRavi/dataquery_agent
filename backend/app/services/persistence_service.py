
import json

from uuid import uuid4

import duckdb
import pandas as pd

from backend.app.services.database_service import (
    DATABASE_PATH,
    DB_LOCK
)

from backend.app.services.reconciliation_service import (
    validate_record_ids
)


def initialize_audit_database():

    with DB_LOCK, duckdb.connect(str(DATABASE_PATH)) as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS operation_history (
                operation_id VARCHAR PRIMARY KEY,
                source_dataset_id VARCHAR NOT NULL,
                lookup_dataset_id VARCHAR,
                output_dataset_id VARCHAR NOT NULL,
                operation_type VARCHAR NOT NULL,
                user_message VARCHAR,
                operation_plan JSON,
                verification_report JSON,
                reconciliation_report JSON,
                initial_record_count BIGINT,
                output_record_count BIGINT,
                modified_record_count BIGINT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def serialize_json(value):

    return json.dumps(
        value,
        default=str,
        allow_nan=False
    )


def persist_operation(
    output,
    source_dataset_id,
    operation_type,
    result,
    operation_plan,
    user_message=None,
    lookup_dataset_id=None
):

    validate_record_ids(output)

    verification = result["verification"]
    reconciliation = result["reconciliation"]

    if operation_type == "lookup":

        verified = (
            verification.get("record_ids_verified")
            and verification.get("lookup_values_verified")
        )

    else:

        verified = verification.get(
            "verification_passed"
        )

    if not verified:

        raise ValueError(
            "Cannot persist an unverified result."
        )

    if not reconciliation["reconciliation_passed"]:

        raise ValueError(
            "Cannot persist an unreconciled result."
        )

    if len(output) != reconciliation["output_record_count"]:

        raise ValueError(
            "Output count does not match reconciliation."
        )

    output_dataset_id = uuid4().hex
    operation_id = uuid4().hex

    table_name = f"dataset_{output_dataset_id}"

    filename = (
        f"result_{operation_type}_"
        f"{output_dataset_id[:8]}.csv"
    )

    with DB_LOCK, duckdb.connect(str(DATABASE_PATH)) as conn:

        source = conn.execute("""
            SELECT dataset_id
            FROM dataset_registry
            WHERE dataset_id = ?
        """, [source_dataset_id]).fetchall()

        if not source:

            raise ValueError("Source dataset not found.")

        conn.register("derived_output", output)

        conn.execute("BEGIN TRANSACTION")

        try:

            conn.execute(f"""
                CREATE TABLE "{table_name}"
                AS SELECT * FROM derived_output
            """)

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
                output_dataset_id,
                filename,
                table_name,
                len(output),
                len(output.columns) - 1
            ])

            conn.execute("""
                INSERT INTO operation_history (
                    operation_id,
                    source_dataset_id,
                    lookup_dataset_id,
                    output_dataset_id,
                    operation_type,
                    user_message,
                    operation_plan,
                    verification_report,
                    reconciliation_report,
                    initial_record_count,
                    output_record_count,
                    modified_record_count
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, [
                operation_id,
                source_dataset_id,
                lookup_dataset_id,
                output_dataset_id,
                operation_type,
                user_message,
                serialize_json(operation_plan),
                serialize_json(verification),
                serialize_json(reconciliation),
                reconciliation["initial_record_count"],
                reconciliation["output_record_count"],
                reconciliation["modified_record_count"]
            ])

            conn.execute("COMMIT")

        except Exception:

            conn.execute("ROLLBACK")
            raise

        finally:

            conn.unregister("derived_output")

    return {
        "operation_id": operation_id,
        "output_dataset_id": output_dataset_id,
        "output_filename": filename,
        "persisted": True
    }


def list_history(dataset_id=None):

    query = """
        SELECT
            operation_id,
            source_dataset_id,
            lookup_dataset_id,
            output_dataset_id,
            operation_type,
            user_message,
            initial_record_count,
            output_record_count,
            modified_record_count,
            created_at
        FROM operation_history
    """

    parameters = []

    if dataset_id:

        query += """
            WHERE source_dataset_id = ?
               OR output_dataset_id = ?
               OR lookup_dataset_id = ?
        """

        parameters = [
            dataset_id,
            dataset_id,
            dataset_id
        ]

    query += " ORDER BY created_at DESC LIMIT 100"

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    ) as conn:

        result = conn.execute(
            query,
            parameters
        ).fetchdf()

    return json.loads(
        result.to_json(
            orient="records",
            date_format="iso"
        )
    )


def get_operation_history(operation_id):

    with DB_LOCK, duckdb.connect(
        str(DATABASE_PATH),
        read_only=True
    ) as conn:

        result = conn.execute("""
            SELECT *
            FROM operation_history
            WHERE operation_id = ?
        """, [operation_id]).fetchdf()

    if result.empty:

        raise ValueError("Operation not found.")

    record = json.loads(
        result.to_json(
            orient="records",
            date_format="iso"
        )
    )[0]

    for field in [
        "operation_plan",
        "verification_report",
        "reconciliation_report"
    ]:

        if isinstance(record[field], str):

            record[field] = json.loads(record[field])

    return record

