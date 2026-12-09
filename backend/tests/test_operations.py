
import pandas as pd
import pytest

from backend.app.schemas.operation_schema import (
    Condition,
    Transformation,
    OperationRequest
)

from backend.app.services.retrieval_service import (
    filter_dataset
)

from backend.app.services.transformation_service import (
    transform_dataset
)

from backend.app.services.operation_service import (
    process_operation
)


@pytest.fixture
def dataset():

    return pd.DataFrame({
        "_record_id": [1, 2, 3, 4, 5],
        "product": [
            "Laptop", "Phone", "Tablet",
            "Laptop", "Phone"
        ],
        "region": [
            "East", "West", "East",
            "South", "East"
        ],
        "revenue": [
            10000, 16000, 5000,
            8000, 20000
        ]
    })


def test_single_filter(dataset):

    result = filter_dataset(
        dataset,
        [
            Condition(
                column="region",
                operator="equals",
                value="East"
            )
        ]
    )

    assert len(result) == 3
    assert result["_record_id"].tolist() == [1, 3, 5]


def test_multiple_filters(dataset):

    result = filter_dataset(
        dataset,
        [
            Condition(
                column="region",
                operator="equals",
                value="East"
            ),
            Condition(
                column="revenue",
                operator="greater_than",
                value=8000
            )
        ],
        "AND"
    )

    assert len(result) == 2
    assert result["_record_id"].tolist() == [1, 5]


def test_or_conditions(dataset):

    result = filter_dataset(
        dataset,
        [
            Condition(
                column="region",
                operator="equals",
                value="East"
            ),
            Condition(
                column="region",
                operator="equals",
                value="West"
            )
        ],
        "OR"
    )

    assert len(result) == 4


def test_between(dataset):

    result = filter_dataset(
        dataset,
        [
            Condition(
                column="revenue",
                operator="between",
                value=[8000, 16000]
            )
        ]
    )

    assert len(result) == 3


def test_contains(dataset):

    result = filter_dataset(
        dataset,
        [
            Condition(
                column="product",
                operator="contains",
                value="Lap"
            )
        ]
    )

    assert len(result) == 2


def test_invalid_column(dataset):

    with pytest.raises(ValueError):

        filter_dataset(
            dataset,
            [
                Condition(
                    column="salary",
                    operator="greater_than",
                    value=5000
                )
            ]
        )


def test_invalid_data_type(dataset):

    with pytest.raises(ValueError):

        filter_dataset(
            dataset,
            [
                Condition(
                    column="revenue",
                    operator="greater_than",
                    value="invalid"
                )
            ]
        )


def test_uppercase(dataset):

    result = transform_dataset(
        dataset,
        [
            Transformation(
                column="product",
                action="uppercase"
            )
        ]
    )

    assert result.iloc[0]["product"] == "LAPTOP"

    # Original data must remain unchanged
    assert dataset.iloc[0]["product"] == "Laptop"


def test_replace(dataset):

    result = transform_dataset(
        dataset,
        [
            Transformation(
                column="region",
                action="replace",
                value="East",
                replacement="Northeast"
            )
        ]
    )

    assert (
        result["region"] == "Northeast"
    ).sum() == 3


def test_protect_record_id(dataset):

    with pytest.raises(ValueError):

        transform_dataset(
            dataset,
            [
                Transformation(
                    column="_record_id",
                    action="set_value",
                    value=100
                )
            ]
        )


def test_combined_operation(dataset):

    request = OperationRequest(
        dataset_id="test",
        operation="filter_and_transform",
        conditions=[
            Condition(
                column="region",
                operator="equals",
                value="East"
            )
        ],
        transformations=[
            Transformation(
                column="product",
                action="uppercase"
            )
        ]
    )

    result = process_operation(dataset, request)

    report = result["reconciliation"]

    assert report["initial_record_count"] == 5
    assert report["output_record_count"] == 3
    assert report["matched_record_count"] == 3
    assert report["unmatched_record_count"] == 2
    assert report["modified_record_count"] == 3
    assert report["excluded_record_count"] == 2
    assert report["reconciliation_passed"] is True


def test_null_filter():

    data = pd.DataFrame({
        "_record_id": [1, 2, 3],
        "revenue": [1000, None, 3000]
    })

    result = filter_dataset(
        data,
        [
            Condition(
                column="revenue",
                operator="is_null"
            )
        ]
    )

    assert result["_record_id"].tolist() == [2]


def test_no_matching_records(dataset):

    request = OperationRequest(
        dataset_id="test",
        operation="filter",
        conditions=[
            Condition(
                column="revenue",
                operator="greater_than",
                value=100000
            )
        ]
    )

    result = process_operation(dataset, request)

    assert result["records"] == []
    assert result["reconciliation"]["output_record_count"] == 0
    assert result["reconciliation"]["excluded_record_count"] == 5
