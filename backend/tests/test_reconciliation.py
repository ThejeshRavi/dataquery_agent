
import pandas as pd
import pytest

from backend.app.services.data_validator import (
    profile_dataset
)

from backend.app.services.reconciliation_service import (
    reconcile_datasets
)


# Sample dataset used across multiple tests
@pytest.fixture
def original_data():

    return pd.DataFrame({
        "_record_id": [1, 2, 3, 4, 5],

        "name": [
            "John",
            "Sarah",
            "David",
            "Priya",
            "Robert"
        ],

        "department": [
            "it",
            "IT",
            "hr",
            "Finance",
            "finance"
        ],

        "salary": [
            90000,
            110000,
            75000,
            95000,
            85000
        ]
    })


# Test 1: Initial dataset profiling
def test_data_profile(original_data):

    result = profile_dataset(original_data)

    assert result["initial_record_count"] == 5
    assert result["total_columns"] == 3
    assert result["missing_cells"] == 0
    assert result["duplicate_records"] == 0
    assert result["completeness_percentage"] == 100


# Test 2: Filter and retrieve records
def test_filter_records(original_data):

    output = original_data[
        original_data["salary"] > 90000
    ].copy()

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 2
    assert result["retained_record_count"] == 2
    assert result["excluded_record_count"] == 3
    assert result["modified_record_count"] == 0
    assert result["unchanged_record_count"] == 2
    assert result["excluded_record_ids"] == [1, 3, 5]
    assert result["reconciliation_passed"] is True


# Test 3: Modified records
def test_modified_records(original_data):

    output = original_data.copy()

    output["department"] = (
        output["department"].str.upper()
    )

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 5
    assert result["modified_record_count"] == 4
    assert result["unchanged_record_count"] == 1
    assert result["modified_cell_count"] == 4
    assert result["modified_record_ids"] == [1, 3, 4, 5]
    assert result["reconciliation_passed"] is True


# Test 4: Multiple changes in a single record
def test_multiple_cell_changes(original_data):

    output = original_data.copy()

    output.loc[0, "salary"] = 100000
    output.loc[0, "department"] = "IT"

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["modified_record_count"] == 1
    assert result["modified_cell_count"] == 2
    assert result["modified_record_ids"] == [1]
    assert result["unchanged_record_count"] == 4

    changes = {
        change["column"]: change
        for change in result["changes"]
    }

    assert changes["salary"]["original_value"] == 90000
    assert changes["salary"]["modified_value"] == 100000

    assert changes["department"]["original_value"] == "it"
    assert changes["department"]["modified_value"] == "IT"


# Test 5: Newly added records
def test_added_record(original_data):

    new_record = pd.DataFrame({
        "_record_id": [6],
        "name": ["Alex"],
        "department": ["IT"],
        "salary": [80000]
    })

    output = pd.concat(
        [original_data, new_record],
        ignore_index=True
    )

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 6
    assert result["added_record_count"] == 1
    assert result["added_record_ids"] == [6]
    assert result["excluded_record_count"] == 0
    assert result["modified_record_count"] == 0
    assert result["reconciliation_passed"] is True


# Test 6: Lookup enrichment
def test_lookup_enrichment(original_data):

    output = original_data.copy()

    output["rating"] = [
        4.5,
        4.8,
        None,
        4.2,
        None
    ]

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 5
    assert result["modified_record_count"] == 3
    assert result["unchanged_record_count"] == 2
    assert result["modified_cell_count"] == 3
    assert result["added_columns"] == ["rating"]
    assert result["modified_record_ids"] == [1, 2, 4]


# Test 7: No changes to the dataset
def test_no_changes(original_data):

    result = reconcile_datasets(
        original_data,
        original_data.copy()
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 5
    assert result["modified_record_count"] == 0
    assert result["unchanged_record_count"] == 5
    assert result["excluded_record_count"] == 0
    assert result["added_record_count"] == 0
    assert result["changes"] == []
    assert result["reconciliation_passed"] is True


# Test 8: No matching records
def test_empty_output(original_data):

    output = original_data.iloc[0:0].copy()

    result = reconcile_datasets(
        original_data,
        output
    )

    assert result["initial_record_count"] == 5
    assert result["output_record_count"] == 0
    assert result["excluded_record_count"] == 5
    assert result["modified_record_count"] == 0
    assert result["unchanged_record_count"] == 0
    assert result["reconciliation_passed"] is True


# Test 9: Duplicate internal record identifiers
def test_duplicate_record_ids(original_data):

    output = original_data.copy()

    output.loc[1, "_record_id"] = 1

    with pytest.raises(ValueError):

        reconcile_datasets(
            original_data,
            output
        )


# Test 10: Missing values and duplicate records
def test_missing_values_and_duplicates():

    data = pd.DataFrame({
        "_record_id": [1, 2, 3],

        "name": [
            "John",
            "John",
            "Sarah"
        ],

        "salary": [
            90000,
            90000,
            None
        ]
    })

    result = profile_dataset(data)

    assert result["initial_record_count"] == 3
    assert result["duplicate_records"] == 1
    assert result["missing_cells"] == 1
    assert result["rows_with_missing_values"] == 1
    assert result["completeness_percentage"] == 83.33
