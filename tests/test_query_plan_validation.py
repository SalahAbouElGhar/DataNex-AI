# tests/test_query_plan_validation.py
import pytest

from validators.validators import validate_query_plan
# ------------------------------------------------------

@pytest.mark.parametrize(
    "query_plan",
    [
        None,
        [],
        "invalid query plan",
    ],
)
# ------------------------------------------------------
def test_validate_query_plan_rejects_invalid_input(query_plan):
    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert result["errors"]
    assert result["warnings"] == []
# ------------------------------------------------------

def test_validate_query_plan_rejects_incomplete_join():
    query_plan = {
        "has_aggregation": False,
        "dimensions": [],
        "measures": [],
        "required_tables": ["prod_tbl"],
        "join_plan": {
            "joins": [
                {
                    "left_table": "prod_tbl",
                }
            ]
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert result["errors"]
    assert any(
        "right_table" in error
        for error in result["errors"]
    )
# ------------------------------------------------------

def test_validate_query_plan_rejects_none_joins():
    query_plan = {
        "has_aggregation": False,
        "dimensions": [],
        "measures": [],
        "required_tables": ["prod_tbl"],
        "join_plan": {
            "joins": None,
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert result["errors"]
# ------------------------------------------------------
def test_validate_query_plan_accepts_valid_aggregated_plan():
    query_plan = {
        "has_aggregation": True,
        "dimensions": ["factory_id"],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "join_plan": {
            "joins": [],
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
    assert result["errors"] == []
    assert result["warnings"] == []
# ------------------------------------------------------

def test_validate_query_plan_accepts_valid_join_plan():
    query_plan = {
        "has_aggregation": False,
        "dimensions": ["factory_id"],
        "measures": [],
        "required_tables": [
            "prod_tbl",
            "factory_tbl",
        ],
        "join_plan": {
            "joins": [
                {
                    "left_table": "prod_tbl",
                    "right_table": "factory_tbl",
                }
            ],
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
    assert result["errors"] == []
    assert result["warnings"] == []


def test_validate_query_plan_rejects_unmapped_required_measure():
    query_plan = {
        "intent": "report",
        "has_aggregation": False,
        "requires_measure": True,
        "requested_measure": "salary",
        "requested_measure_column": None,
        "dimensions": ["department_id"],
        "measures": [],
        "required_tables": ["employee_tbl"],
        "join_plan": {
            "joins": [],
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert result["errors"]
    assert any(
        "measure" in error.lower()
        and (
            "mapped" in error.lower()
            or "schema" in error.lower()
        )
        for error in result["errors"]
    )
def make_valid_query_plan():

    return {
        "dimensions": [],
        "measures": [],
        "required_tables": ["employee_tbl"],
        "has_aggregation": False,
    }
def test_validate_query_plan_accepts_missing_limit_strategy():

    query_plan = make_valid_query_plan()

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
def test_validate_query_plan_accepts_valid_limit_strategy():

    query_plan = make_valid_query_plan()

    query_plan["limit_strategy"] = {
        "type": "top_n",
        "limit": 10,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
@pytest.mark.parametrize(
    "limit_strategy",
    [
        {},
        [],
        "top_n",
        False,
        {"type": "top_n"},
        {"limit": 10},
        {"type": "unknown_limit", "limit": 10},
        {"type": "top_n", "limit": 0},
        {"type": "top_n", "limit": -5},
        {"type": "top_n", "limit": "10"},
        {"type": "top_n", "limit": None},
        {"type": "top_n", "limit": True},
        {"type": "top_n", "limit": 10.0},
    ]
)

def test_validate_query_plan_rejects_invalid_limit_strategy(
    limit_strategy
):

    query_plan = make_valid_query_plan()
    query_plan["limit_strategy"] = limit_strategy

    result = validate_query_plan(query_plan)

    assert result["valid"] is False

def test_validate_query_plan_accepts_valid_having_condition():

    query_plan = make_valid_query_plan()

    query_plan["having_condition"] = {
        "function": "SUM",
        "column": "salary",
        "operator": ">",
        "value": 1000,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True

@pytest.mark.parametrize(
    "having_condition",
    [
        {},
        [],
        "",
        False,
        "invalid",
        123,
    ]
)
def test_validate_query_plan_rejects_invalid_having_condition(
    having_condition
):

    query_plan = make_valid_query_plan()
    query_plan["having_condition"] = having_condition

    result = validate_query_plan(query_plan)

    assert result["valid"] is False

@pytest.mark.parametrize(
    "missing_field",
    [
        "function",
        "column",
        "operator",
        "value",
    ]
)
def test_validate_query_plan_rejects_incomplete_having_condition(
    missing_field
):

    condition = {
        "function": "SUM",
        "column": "salary",
        "operator": ">",
        "value": 1000,
    }

    condition.pop(missing_field)

    query_plan = make_valid_query_plan()
    query_plan["having_condition"] = condition

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
def test_validate_query_plan_rejects_unsupported_having_function():

    query_plan = make_valid_query_plan()

    query_plan["having_condition"] = {
        "function": "UNKNOWN_FUNC",
        "column": "salary",
        "operator": ">",
        "value": 1000,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False

    assert any(
        "function" in error.lower()
        for error in result["errors"]
    )
@pytest.mark.parametrize(
    "operator",
    [
        "LIKE",
        "XOR",
        "BETWEEN",
        "IN",
    ]
)
def test_validate_query_plan_rejects_unsupported_having_operator(
    operator
):

    query_plan = make_valid_query_plan()

    query_plan["having_condition"] = {
        "function": "SUM",
        "column": "salary",
        "operator": operator,
        "value": 1000,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False

    assert any(
        "operator" in error.lower()
        for error in result["errors"]
    )
def test_validate_query_plan_accepts_legacy_time_filter():

    query_plan = make_valid_query_plan()

    query_plan["date_columns"] = ["prod_date"]

    query_plan["time_filter"] = {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
def test_validate_query_plan_accepts_calendar_time_filter():

    query_plan = make_valid_query_plan()

    query_plan["date_columns"] = ["prod_date"]

    query_plan["time_filter"] = {
        "type": "relative_period",
        "period": "month",
        "offset": -1,
        "range_type": "calendar",
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
def test_validate_query_plan_accepts_missing_time_filter():

    query_plan = make_valid_query_plan()

    query_plan["time_filter"] = None

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
@pytest.mark.parametrize(
    "time_filter",
    [
        {},
        [],
        "",
        False,
        "invalid",
        123,
    ]
)
def test_validate_query_plan_rejects_invalid_time_filter(
    time_filter
):

    query_plan = make_valid_query_plan()
    query_plan["time_filter"] = time_filter

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
@pytest.mark.parametrize(
    "missing_field",
    [
        "type",
        "period",
        "offset",
    ]
)
def test_validate_query_plan_rejects_incomplete_time_filter(
    missing_field
):

    time_filter = {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    time_filter.pop(missing_field)

    query_plan = make_valid_query_plan()
    query_plan["date_columns"] = ["prod_date"]
    query_plan["time_filter"] = time_filter

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("type", "unknown_type"),
        ("period", "week"),
        ("period", []),
        ("offset", -5),
        ("offset", "0"),
        ("offset", True),
        ("offset", 0.0),
        ("range_type", "weekly"),
        ("range_type", []),
    ]
)
def test_validate_query_plan_rejects_unsupported_time_filter_values(
    field,
    invalid_value
):

    time_filter = {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    time_filter[field] = invalid_value

    query_plan = make_valid_query_plan()
    query_plan["date_columns"] = ["prod_date"]
    query_plan["time_filter"] = time_filter

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
def test_validate_query_plan_rejects_time_filter_without_date_columns():

    query_plan = make_valid_query_plan()

    query_plan["time_filter"] = {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    query_plan["date_columns"] = []

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
def test_count_requires_resolvable_target():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": None,
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": True,
        "requested_measure": "production",
        "requested_measure_column": "qty",
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert "COUNT_TARGET_REQUIRED" in result["errors"]

def test_count_rows_with_valid_target_is_accepted():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {"type": "rows"},
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True


def test_count_distinct_with_valid_target_is_accepted():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {
            "type": "distinct",
            "column": "prod_id",
        },
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
        "schema": {
            "tables": {
                "prod_tbl": ["factory_id", "prod_id", "prod_date", "qty"]
            }
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True

def test_count_distinct_rejects_unknown_column():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {
            "type": "distinct",
            "column": "unknown_column",
        },
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
        "schema": {
            "tables": {
                "prod_tbl": ["factory_id", "prod_id", "prod_date", "qty"]
            }
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False

def test_count_rejects_unsupported_target_type():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {
            "type": "average",
            "column": "qty",
        },
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False


def test_count_distinct_requires_column():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {
            "type": "distinct",
        },
        "dimensions": [],
        "measures": ["qty"],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
def test_count_rows_does_not_require_measure():
    query_plan = {
        "intent": "kpi",
        "aggregation_function": "COUNT",
        "count_target": {"type": "rows"},
        "dimensions": [],
        "measures": [],
        "required_tables": ["prod_tbl"],
        "has_aggregation": True,
        "requires_measure": False,
        "schema": {
            "tables": {
                "prod_tbl": ["factory_id", "prod_id", "prod_date", "qty"]
            }
        },
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
# ======================================================
# MEASURE VALIDATION TESTS
# ======================================================

def test_validate_query_plan_accepts_legacy_plan_without_measure_validation():

    query_plan = make_valid_query_plan()

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
    assert result["errors"] == []


@pytest.mark.parametrize(
    "status",
    [
        "VALID",
        "UNKNOWN_METADATA",
        "NOT_APPLICABLE",
    ],
)
def test_validate_query_plan_accepts_valid_measure_validation(status):

    query_plan = make_valid_query_plan()

    query_plan["measure_validation"] = {
        "status": status,
        "is_valid": True,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is True
    assert result["errors"] == []


@pytest.mark.parametrize(
    ("status", "expected_error"),
    [
        (
            "INCOMPATIBLE_TYPE",
            "MEASURE_AGGREGATION_INCOMPATIBLE",
        ),
        (
            "AMBIGUOUS_COLUMN",
            "MEASURE_COLUMN_AMBIGUOUS",
        ),
        (
            "COLUMN_NOT_FOUND",
            "MEASURE_COLUMN_NOT_FOUND",
        ),
        (
            "UNSUPPORTED_AGGREGATION",
            "MEASURE_AGGREGATION_UNSUPPORTED",
        ),
    ],
)
def test_validate_query_plan_rejects_invalid_measure_validation(
    status,
    expected_error,
):

    query_plan = make_valid_query_plan()

    query_plan["measure_validation"] = {
        "status": status,
        "is_valid": False,
    }

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert expected_error in result["errors"]


@pytest.mark.parametrize(
    "measure_validation",
    [
        None,
        [],
        {},
        {
            "status": "UNKNOWN_STATUS",
            "is_valid": True,
        },
        {
            "status": "INCOMPATIBLE_TYPE",
            "is_valid": True,
        },
        {
            "status": "VALID",
            "is_valid": False,
        },
    ],
)
def test_validate_query_plan_rejects_malformed_measure_validation(
    measure_validation,
):

    query_plan = make_valid_query_plan()
    query_plan["measure_validation"] = measure_validation

    result = validate_query_plan(query_plan)

    assert result["valid"] is False
    assert "MEASURE_VALIDATION_INVALID" in result["errors"]