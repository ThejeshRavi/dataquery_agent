
import pandas as pd

from backend.app.schemas.operation_schema import (
    OperationRequest
)

from backend.app.services.verification_service import (
    verify_operation
)


def sample_data():

    return pd.DataFrame({
        "_record_id": [1, 2, 3, 4, 5],
        "region": [
            "East", "West", "East",
            "North", "East"
        ],
        "revenue": [
            10000, 5000, 7000,
            12000, 20000
        ]
    })


def sample_request():

    return OperationRequest(
        dataset_id="test",
        operation="filter",
        conditions=[
            {
                "column": "region",
                "operator": "equals",
                "value": "East"
            },
            {
                "column": "revenue",
                "operator": "greater_than",
                "value": 8000
            }
        ],
        logic="AND"
    )


def test_correct_output():

    original = sample_data()

    output = original[
        original["_record_id"].isin([1, 5])
    ].copy()

    result = verify_operation(
        original, output, sample_request()
    )

    assert result["verification_passed"]
    assert result["expected_record_count"] == 2


def test_missing_record():

    original = sample_data()

    output = original[
        original["_record_id"] == 1
    ].copy()

    result = verify_operation(
        original, output, sample_request()
    )

    assert not result["verification_passed"]
    assert result["missing_record_ids"] == [5]


def test_unexpected_record():

    original = sample_data()

    output = original[
        original["_record_id"].isin([1, 2, 5])
    ].copy()

    result = verify_operation(
        original, output, sample_request()
    )

    assert not result["verification_passed"]
    assert result["unexpected_record_ids"] == [2]


def test_correct_count_wrong_records():

    original = sample_data()

    output = original[
        original["_record_id"].isin([1, 2])
    ].copy()

    result = verify_operation(
        original, output, sample_request()
    )

    assert result["record_count_verified"]
    assert not result["record_ids_verified"]
    assert not result["verification_passed"]


def test_unauthorized_modification():

    original = sample_data()

    output = original[
        original["_record_id"].isin([1, 5])
    ].copy()

    output.loc[
        output["_record_id"] == 1,
        "revenue"
    ] = 99999

    result = verify_operation(
        original, output, sample_request()
    )

    assert not result["verification_passed"]
    assert result["unauthorized_change_count"] == 1


def test_unexpected_column():

    original = sample_data()

    output = original[
        original["_record_id"].isin([1, 5])
    ].copy()

    output["unexpected_column"] = "test"

    result = verify_operation(
        original, output, sample_request()
    )

    assert not result["schema_verified"]
    assert not result["verification_passed"]


def test_no_matching_records():

    original = sample_data()

    request = OperationRequest(
        dataset_id="test",
        operation="filter",
        conditions=[
            {
                "column": "revenue",
                "operator": "greater_than",
                "value": 100000
            }
        ]
    )

    output = original.iloc[0:0].copy()

    result = verify_operation(
        original, output, request
    )

    assert result["verification_passed"]
    assert result["expected_record_count"] == 0
