
import pandas as pd
import pytest

from backend.app.services import database_service
from backend.app.services import persistence_service

from backend.app.services.operation_service import (
    process_operation
)

from backend.app.schemas.operation_schema import (
    OperationRequest
)

from backend.app.services.export_service import (
    export_dataset
)


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):

    database_path = tmp_path / "test.duckdb"

    monkeypatch.setattr(
        database_service,
        "DATABASE_PATH",
        database_path
    )

    monkeypatch.setattr(
        persistence_service,
        "DATABASE_PATH",
        database_path
    )

    database_service.initialize_database()

    persistence_service.initialize_audit_database()

    df = pd.DataFrame({
        "region": ["East", "West", "East"],
        "revenue": [10000, 5000, 7000]
    })

    return database_service.save_dataset(
        df,
        "test_sales.csv"
    )["dataset_id"]


def create_result(dataset_id):

    original = database_service.load_dataset(
        dataset_id
    )

    request = OperationRequest(
        dataset_id=dataset_id,
        operation="filter",
        conditions=[
            {
                "column": "region",
                "operator": "equals",
                "value": "East"
            }
        ]
    )

    return process_operation(
        original,
        request,
        persist=True,
        user_message="Retrieve East records"
    )


def test_persist_output(isolated_database):

    result = create_result(isolated_database)

    assert result["persisted"] is True

    output = database_service.load_dataset(
        result["output_dataset_id"]
    )

    assert len(output) == 2


def test_preserve_record_ids(isolated_database):

    result = create_result(isolated_database)

    output = database_service.load_dataset(
        result["output_dataset_id"]
    )

    assert set(output["_record_id"]) == {1, 3}


def test_original_unchanged(isolated_database):

    create_result(isolated_database)

    original = database_service.load_dataset(
        isolated_database
    )

    assert len(original) == 3


def test_audit_history(isolated_database):

    result = create_result(isolated_database)

    history = persistence_service.get_operation_history(
        result["operation_id"]
    )

    assert history["initial_record_count"] == 3
    assert history["output_record_count"] == 2

    assert (
        history["source_dataset_id"]
        == isolated_database
    )


def test_csv_export(isolated_database):

    result = create_result(isolated_database)

    exported = export_dataset(
        result["output_dataset_id"],
        "csv"
    )

    content = exported["content"].decode("utf-8-sig")

    assert "East" in content
    assert "West" not in content
    assert "_record_id" not in content


def test_excel_export(isolated_database):

    result = create_result(isolated_database)

    exported = export_dataset(
        result["output_dataset_id"],
        "xlsx"
    )

    assert exported["content"].startswith(b"PK")
