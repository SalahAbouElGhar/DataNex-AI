import pytest

from schema.schema_utils import (
    validate_measure_aggregation,
)


def make_registry(
    column_name="qty",
    data_type="DECIMAL",
    table_name="product_tbl",
):
    return {
        "tables": {
            table_name: {
                "columns": {
                    column_name: {
                        "column_name": column_name,
                        "table_name": table_name,
                        "metadata": (
                            {"data_type": data_type}
                            if data_type is not None
                            else {}
                        ),
                    }
                },
                "indexes": [],
            }
        }
    }


def validate(
    column="qty",
    aggregation="SUM",
    registry=None,
    required_tables=None,
):
    return validate_measure_aggregation(
        measure_column=column,
        aggregation_function=aggregation,
        database_schema_registry=(
            registry or make_registry()
        ),
        required_tables=(
            required_tables or ["product_tbl"]
        ),
    )


# ======================================================
# NUMERIC AGGREGATIONS
# ======================================================

@pytest.mark.parametrize(
    "data_type",
    [
        "SMALLINT",
        "INTEGER",
        "INT8",
        "BIGINT",
        "SERIAL",
        "SERIAL8",
        "BIGSERIAL",
        "DECIMAL",
        "NUMERIC",
        "MONEY",
        "SMALLFLOAT",
        "FLOAT",
        "DOUBLE PRECISION",
    ],
)
@pytest.mark.parametrize("aggregation", ["SUM", "AVG"])
def test_numeric_types_are_valid_for_sum_and_avg(
    data_type,
    aggregation,
):
    result = validate(
        aggregation=aggregation,
        registry=make_registry(data_type=data_type),
    )

    assert result["status"] == "VALID"
    assert result["is_valid"] is True


def test_interval_is_valid_for_sum():

    result = validate(
        aggregation="SUM",
        registry=make_registry(
            data_type="INTERVAL"
        ),
    )

    assert result["status"] == "VALID"


def test_char_is_rejected_for_sum():

    result = validate(
        aggregation="SUM",
        registry=make_registry(
            data_type="CHAR"
        ),
    )

    assert result["status"] == "INCOMPATIBLE_TYPE"
    assert result["is_valid"] is False


def test_boolean_is_rejected_for_avg():

    result = validate(
        aggregation="AVG",
        registry=make_registry(
            data_type="BOOLEAN"
        ),
    )

    assert result["status"] == "INCOMPATIBLE_TYPE"


# ======================================================
# NON-NUMERIC AGGREGATIONS
# ======================================================

@pytest.mark.parametrize(
    ("aggregation", "data_type"),
    [
        ("COUNT", "CHAR"),
        ("MIN", "CHAR"),
        ("MAX", "DATE"),
        ("MIN", "DATETIME"),
    ],
)
def test_non_numeric_types_are_valid_when_supported(
    aggregation,
    data_type,
):

    result = validate(
        aggregation=aggregation,
        registry=make_registry(
            data_type=data_type
        ),
    )

    assert result["status"] == "VALID"


@pytest.mark.parametrize(
    "data_type",
    [
        "TEXT",
        "BYTE",
        "BLOB",
        "CLOB",
        "LIST",
        "MULTISET",
        "SET",
        "ROW",
        "COLLECTION",
        "OPAQUE",
    ],
)
@pytest.mark.parametrize(
    "aggregation",
    ["SUM", "AVG", "COUNT", "MIN", "MAX"],
)
def test_unsupported_aggregate_types_are_rejected(
    data_type,
    aggregation,
):

    result = validate(
        aggregation=aggregation,
        registry=make_registry(
            data_type=data_type
        ),
    )

    assert result["status"] == "INCOMPATIBLE_TYPE"
    assert result["is_valid"] is False


# ======================================================
# UNKNOWN METADATA
# ======================================================

def test_missing_metadata_preserves_legacy_behavior():

    result = validate(
        aggregation="SUM",
        registry=make_registry(data_type=None),
    )

    assert result["status"] == "UNKNOWN_METADATA"
    assert result["is_valid"] is True
    assert result["metadata_available"] is False


# ======================================================
# COLUMN RESOLUTION
# ======================================================

def test_missing_column_returns_column_not_found():

    result = validate(
        column="salary",
        aggregation="SUM",
    )

    assert result["status"] == "COLUMN_NOT_FOUND"


def test_duplicate_column_owners_return_ambiguous_column():

    registry = {
        "tables": {
            "product_tbl": {
                "columns": {
                    "qty": {
                        "column_name": "qty",
                        "metadata": {
                            "data_type": "DECIMAL"
                        },
                    }
                }
            },
            "sales_tbl": {
                "columns": {
                    "qty": {
                        "column_name": "qty",
                        "metadata": {
                            "data_type": "INTEGER"
                        },
                    }
                }
            },
        }
    }

    result = validate(
        registry=registry,
        required_tables=[
            "product_tbl",
            "sales_tbl",
        ],
    )

    assert result["status"] == "AMBIGUOUS_COLUMN"
    assert result["is_valid"] is False


def test_registry_ignores_unrequired_tables():

    registry = {
        "tables": {
            "product_tbl": {
                "columns": {
                    "qty": {
                        "column_name": "qty",
                        "metadata": {
                            "data_type": "CHAR"
                        },
                    }
                }
            },
            "sales_tbl": {
                "columns": {
                    "qty": {
                        "column_name": "qty",
                        "metadata": {
                            "data_type": "DECIMAL"
                        },
                    }
                }
            },
        }
    }

    result = validate(
        aggregation="SUM",
        registry=registry,
        required_tables=["sales_tbl"],
    )

    assert result["status"] == "VALID"
    assert result["table_name"] == "sales_tbl"


def test_column_resolution_is_case_insensitive():

    result = validate(
        column="QTY",
        aggregation="SUM",
        registry=make_registry(
            column_name="qty",
            data_type="DECIMAL",
        ),
    )

    assert result["status"] == "VALID"
    assert result["column_name"] == "qty"


# ======================================================
# AGGREGATION VALIDATION
# ======================================================

def test_missing_aggregation_returns_not_applicable():

    result = validate(
        aggregation=None,
    )

    assert result["status"] == "NOT_APPLICABLE"
    assert result["is_valid"] is True


def test_unsupported_aggregation_returns_clear_status():

    result = validate(
        aggregation="MEDIAN",
    )

    assert result["status"] == "UNSUPPORTED_AGGREGATION"
    assert result["is_valid"] is False