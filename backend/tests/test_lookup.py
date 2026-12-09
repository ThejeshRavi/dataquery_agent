
import pandas as pd
import pytest

from backend.app.schemas.lookup_schema import (
    LookupRequest
)

from backend.app.services.lookup_service import (
    process_lookup
)


@pytest.fixture
def source_data():

    return pd.DataFrame({
        "_record_id": [1, 2, 3, 4],
        "product": [
            "Laptop",
            "Phone",
            "Tablet",
            "Monitor"
        ],
        "revenue": [
            10000,
            16000,
            7500,
            5000
        ]
    })


@pytest.fixture
def lookup_data():

    return pd.DataFrame({
        "product": [
            "Laptop",
            "Phone",
            "Tablet"
        ],
        "category": [
            "Computers",
            "Mobile",
            "Electronics"
        ]
    })


def make_request(**changes):

    data = {
        "source_dataset_id": "source",
        "lookup_dataset_id": "lookup",
        "source_key": "product",
        "lookup_key": "product",
        "return_columns": ["category"],
        "join_type": "left"
    }

    data.update(changes)

    return LookupRequest(**data)


def test_left_lookup(source_data, lookup_data):

    result = process_lookup(
        source_data,
        lookup_data,
        make_request()
    )

    report = result["reconciliation"]

    assert report["initial_record_count"] == 4
    assert report["output_record_count"] == 4
    assert report["matched_record_count"] == 3
    assert report["unmatched_record_count"] == 1
    assert report["modified_record_count"] == 3
    assert report["unchanged_record_count"] == 1

    assert result["records"][0]["category"] == "Computers"
    assert result["records"][3]["category"] is None


def test_inner_lookup(source_data, lookup_data):

    result = process_lookup(
        source_data,
        lookup_data,
        make_request(join_type="inner")
    )

    report = result["reconciliation"]

    assert report["output_record_count"] == 3
    assert report["excluded_record_count"] == 1
    assert report["excluded_record_ids"] == [4]


def test_duplicate_lookup_keys(
    source_data,
    lookup_data
):

    duplicate = pd.concat(
        [lookup_data, lookup_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):

        process_lookup(
            source_data,
            duplicate,
            make_request()
        )


def test_invalid_source_column(
    source_data,
    lookup_data
):

    with pytest.raises(ValueError):

        process_lookup(
            source_data,
            lookup_data,
            make_request(source_key="invalid")
        )


def test_invalid_lookup_column(
    source_data,
    lookup_data
):

    with pytest.raises(ValueError):

        process_lookup(
            source_data,
            lookup_data,
            make_request(lookup_key="invalid")
        )


def test_invalid_return_column(
    source_data,
    lookup_data
):

    with pytest.raises(ValueError):

        process_lookup(
            source_data,
            lookup_data,
            make_request(
                return_columns=["invalid"]
            )
        )


def test_original_data_preserved(
    source_data,
    lookup_data
):

    original = source_data.copy(deep=True)

    process_lookup(
        source_data,
        lookup_data,
        make_request()
    )

    pd.testing.assert_frame_equal(
        source_data,
        original
    )


def test_missing_lookup_key(
    source_data,
    lookup_data
):

    lookup_data.loc[0, "product"] = None

    with pytest.raises(ValueError):

        process_lookup(
            source_data,
            lookup_data,
            make_request()
        )


def test_lookup_verification(
    source_data,
    lookup_data
):

    result = process_lookup(
        source_data,
        lookup_data,
        make_request()
    )

    assert result["verification"][
        "record_ids_verified"
    ] is True

    assert result["verification"][
        "lookup_values_verified"
    ] is True


def test_multiple_source_matches(
    source_data,
    lookup_data
):

    extra = pd.DataFrame({
        "_record_id": [5],
        "product": ["Laptop"],
        "revenue": [12000]
    })

    source_data = pd.concat(
        [source_data, extra],
        ignore_index=True
    )

    result = process_lookup(
        source_data,
        lookup_data,
        make_request()
    )

    report = result["reconciliation"]

    assert report["initial_record_count"] == 5
    assert report["output_record_count"] == 5
    assert report["matched_record_count"] == 4
    assert report["unmatched_record_count"] == 1
