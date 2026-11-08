import pytest

from tests.data.regression_test_cases import (
    RANKING_SELECTION_REGRESSION_CASES,
)
from tests.data.test_fixtures import TEST_PRODUCTION_SCHEMA

from reasoning.sql_reasoning import build_query_plan
from compiler.query_ast import build_ast
from compiler.ast_compiler import compile_sql_ast


# ---------------------------------------------------
# Helpers
# ---------------------------------------------------

def normalize_sql(sql):
    """Normalize SQL before semantic substring assertions."""

    if sql is None:
        return ""

    return " ".join(
        line.strip()
        for line in sql.splitlines()
        if line.strip()
    )


def compile_case(case):
    query_plan = build_query_plan(
        case["prompt"],
        TEST_PRODUCTION_SCHEMA,
    )

    ast = build_ast(query_plan)

    sql = compile_sql_ast(
        ast,
        query_plan["schema"],
        query_plan["alias_map"],
    )

    return query_plan, ast, sql


# ---------------------------------------------------
# End-to-end regression suite
# ---------------------------------------------------

@pytest.mark.parametrize(
    "case",
    RANKING_SELECTION_REGRESSION_CASES,
    ids=[case["id"] for case in RANKING_SELECTION_REGRESSION_CASES],
)
def test_ranking_selection_regression(case):
    query_plan, ast, sql = compile_case(case)
    expected = case["expected"]

    # -------------------------
    # Query Plan
    # -------------------------

    assert query_plan["intent"] == expected["intent"]
    assert (
        query_plan["aggregation_function"]
        == expected["aggregation_function"]
    )
    assert query_plan["has_aggregation"] == expected["has_aggregation"]
    assert query_plan["dimensions"] == expected["dimensions"]
    assert query_plan["group_dimensions"] == expected["group_dimensions"]
    assert query_plan["order_strategy"] == expected["order_strategy"]
    assert query_plan["limit_strategy"] == expected["limit_strategy"]

    if "time_filter" in expected:
        assert query_plan["time_filter"] == expected["time_filter"]

    # -------------------------
    # AST
    # -------------------------

    assert ast["group_by"] == expected["ast_group_by"]
    assert ast["order_by"] == expected["ast_order_by"]
    assert ast["limit"] == expected["ast_limit"]

    # -------------------------
    # SQL
    # -------------------------

    normalized = normalize_sql(sql).lower()

    for required in expected["sql_required"]:
        assert required.lower() in normalized, (
            f"Missing expected SQL fragment {required!r}\n"
            f"Generated SQL: {sql}"
        )

    for forbidden in expected["sql_forbidden"]:
        assert forbidden.lower() not in normalized, (
            f"Forbidden SQL fragment {forbidden!r} was generated.\n"
            f"Generated SQL: {sql}"
        )


@pytest.mark.parametrize(
    (
        "prompt",
        "period",
        "offset",
        "required_fragments",
    ),
    [
        (
            "production this month",
            "month",
            0,
            [
                "pt.prod_date >= MDY(MONTH(TODAY), 1, YEAR(TODAY))",
                "pt.prod_date < ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), 1)",
            ],
        ),
        (
            "production last month",
            "month",
            -1,
            [
                "pt.prod_date >= ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), -1)",
                "pt.prod_date < MDY(MONTH(TODAY), 1, YEAR(TODAY))",
            ],
        ),
        (
            "production this year",
            "year",
            0,
            [
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY))",
                "pt.prod_date < MDY(1, 1, YEAR(TODAY) + 1)",
            ],
        ),
        (
            "production last year",
            "year",
            -1,
            [
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY) - 1)",
                "pt.prod_date < MDY(1, 1, YEAR(TODAY))",
            ],
        ),

        (
            "الإنتاج هذا الشهر",
            "month",
            0,
            [
                "pt.prod_date >= MDY(MONTH(TODAY), 1, YEAR(TODAY))",
                "pt.prod_date < ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), 1)",
            ],
        ),
        (
            "الإنتاج الشهر الماضي",
            "month",
            -1,
            [
                "pt.prod_date >= ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), -1)",
                "pt.prod_date < MDY(MONTH(TODAY), 1, YEAR(TODAY))",
            ],
        ),
        (
            "الإنتاج السنة الحالية",
            "year",
            0,
            [
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY))",
                "pt.prod_date < MDY(1, 1, YEAR(TODAY) + 1)",
            ],
        ),
        (
            "الإنتاج السنة الماضية",
            "year",
            -1,
            [
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY) - 1)",
                "pt.prod_date < MDY(1, 1, YEAR(TODAY))",
            ],
        ),

    ],
)
def test_calendar_periods_end_to_end(
    prompt,
    period,
    offset,
    required_fragments,
):
    query_plan, ast, sql = compile_case({"prompt": prompt})

    # Query Plan: the user's intent must be recognized.
    assert query_plan["time_filter"] == {
        "type": "relative_period",
        "period": period,
        "offset": offset,
        "range_type": "calendar",
    }

    # AST: the calendar marker must not be lost.
    time_nodes = [
        node
        for node in ast["where"]
        if node.get("type") == "relative_period"
    ]

    assert len(time_nodes) == 1
    assert time_nodes[0]["range_type"] == "calendar"

    # SQL: both calendar boundaries must be generated.
    normalized = normalize_sql(sql).lower()

    for fragment in required_fragments:
        assert fragment.lower() in normalized, (
            f"Missing expected SQL fragment: {fragment!r}\n"
            f"Generated SQL:\n{sql}"
        )

    assert "today - 30" not in normalized
    assert "today - 365" not in normalized


@pytest.mark.parametrize(
    ("prompt", "offset", "expected_sql"),
    [
        (
            "production today",
            0,
            "pt.prod_date = TODAY",
        ),
        (
            "production yesterday",
            -1,
            "pt.prod_date = TODAY - 1",
        ),
        (
            "الإنتاج اليوم",
            0,
            "pt.prod_date = TODAY",
        ),
        (
            "الإنتاج امبارح",
            -1,
            "pt.prod_date = TODAY - 1",
        ),
    ],
)

def test_day_periods_end_to_end(prompt, offset, expected_sql):
    query_plan, ast, sql = compile_case({"prompt": prompt})

    # Query Plan
    assert query_plan["time_filter"] == {
        "type": "relative_period",
        "period": "day",
        "offset": offset,
    }

    # AST
    time_nodes = [
        node
        for node in ast["where"]
        if node.get("type") == "relative_period"
    ]

    assert len(time_nodes) == 1
    assert time_nodes[0]["period"] == "day"
    assert time_nodes[0]["offset"] == offset
    assert "range_type" not in time_nodes[0]

    # SQL
    normalized = normalize_sql(sql).lower()

    assert expected_sql.lower() in normalized, (
        f"Expected SQL fragment: {expected_sql!r}\n"
        f"Generated SQL:\n{sql}"
    )

def test_raw_request_without_date_uses_default_limit_not_today():
    query_plan, ast, sql = compile_case({
        "prompt": "show production transactions",
    })

    # The request should not acquire an unrequested date filter.
    assert query_plan["intent"] == "raw"
    assert query_plan["time_filter"] is None

    # A safe default row limit should be applied.
    assert query_plan["limit_strategy"] == {
        "type": "first_n",
        "limit": 100,
    }

    # The AST must not contain an automatically added date condition.
    assert not any(
        node.get("type") == "relative_period"
        for node in ast["where"]
    )

    assert ast["limit"] == {
        "type": "first_n",
        "count": 100,
    }

    normalized = normalize_sql(sql).lower()

    assert "first 100" in normalized
    assert "pt.prod_date = today" not in normalized


def test_report_does_not_receive_raw_default_limit():
    query_plan, ast, sql = compile_case({
        "prompt": "production report this month",
    })

    assert query_plan["intent"] == "report"
    assert query_plan["limit_strategy"] is None
    assert ast["limit"] is None

    normalized = normalize_sql(sql).lower()
    assert "first 100" not in normalized

def test_arabic_raw_request_uses_default_limit_without_today():
    query_plan, ast, sql = compile_case({
        "prompt": "اعرض معاملات الإنتاج",
    })

    assert query_plan["intent"] == "raw"
    assert query_plan["time_filter"] is None

    assert query_plan["limit_strategy"] == {
        "type": "first_n",
        "limit": 100,
    }

    assert ast["limit"] == {
        "type": "first_n",
        "count": 100,
    }

    assert not any(
        node.get("type") == "relative_period"
        for node in ast["where"]
    )

    normalized = normalize_sql(sql).lower()

    assert "first 100" in normalized
    assert "prod_date = today" not in normalized

def test_raw_explicit_limit_is_preserved():
    query_plan, ast, sql = compile_case({
        "prompt": "first 5 production transactions",
    })

    assert query_plan["intent"] == "raw"

    # Preserve the user's explicit limit.
    assert query_plan["limit_strategy"] == {
        "type": "first_n",
        "limit": 5,
    }

    assert ast["limit"] == {
        "type": "first_n",
        "count": 5,
    }

    normalized = normalize_sql(sql).lower()

    assert "first 5" in normalized
    assert "first 100" not in normalized

def test_raw_request_with_explicit_date_keeps_date_and_default_limit():
    query_plan, ast, sql = compile_case({
        "prompt": "show production transactions today",
    })

    # Preserve the date explicitly requested by the user.
    assert query_plan["time_filter"] == {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    # Apply the default limit because no explicit limit was given.
    assert query_plan["limit_strategy"] == {
        "type": "first_n",
        "limit": 100,
    }

    assert ast["limit"] == {
        "type": "first_n",
        "count": 100,
    }

    assert any(
        node.get("type") == "relative_period"
        and node.get("period") == "day"
        and node.get("offset") == 0
        for node in ast["where"]
    )

    normalized = normalize_sql(sql).lower()

    assert "first 100" in normalized
    assert "pt.prod_date = today" in normalized

def test_arabic_first_n_limit_end_to_end():
    query_plan, ast, sql = compile_case({
        "prompt": "أول 5 معاملات إنتاج",
    })

    assert query_plan["intent"] == "raw"

    assert query_plan["limit_strategy"] == {
        "type": "first_n",
        "limit": 5,
    }

    assert ast["limit"] == {
        "type": "first_n",
        "count": 5,
    }

    assert query_plan["order_strategy"] == {
        "type": "earliest_date",
        "column": "prod_date",
    }

    assert ast["order_by"] == [
        {"column": "prod_date", "direction": "ASC"}
    ]

    normalized = normalize_sql(sql).lower()

    assert "first 5" in normalized
    assert "first 100" not in normalized


def test_arabic_latest_n_limit_end_to_end():
    query_plan, ast, sql = compile_case({
        "prompt": "آخر 10 معاملات إنتاج",
    })

    assert query_plan["intent"] == "raw"

    assert query_plan["limit_strategy"] == {
        "type": "latest_n",
        "limit": 10,
    }

    assert ast["limit"] == {
        "type": "latest_n",
        "count": 10,
    }

    assert query_plan["order_strategy"] == {
        "type": "latest_date",
        "column": "prod_date",
    }

    assert ast["order_by"] == [
        {"column": "prod_date", "direction": "DESC"}
    ]

    normalized = normalize_sql(sql).lower()

    assert "first 10" in normalized
    assert "first 100" not in normalized

def test_arabic_top_n_limit_end_to_end():
    query_plan, ast, sql = compile_case({
        "prompt": "أفضل 3 مصانع",
    })

    assert query_plan["limit_strategy"] == {
        "type": "top_n",
        "limit": 3,
    }

    assert ast["limit"] == {
        "type": "top_n",
        "count": 3,
    }
    assert query_plan["order_strategy"]["type"] == "measure_desc"

    assert (
        query_plan["order_strategy"]["measure"]
        in query_plan["measures"]
    )

    assert ast["order_by"]
    assert ast["order_by"][0]["direction"] == "DESC"

    normalized = normalize_sql(sql).lower()

    assert "first 3" in normalized
    assert "first 100" not in normalized


def test_arabic_bottom_n_limit_end_to_end():
    query_plan, ast, sql = compile_case({
        "prompt": "أقل 4 مصانع",
    })

    assert query_plan["aggregation_function"] == "SUM"

    assert query_plan["limit_strategy"] == {
        "type": "bottom_n",
        "limit": 4,
    }

    assert ast["limit"] == {
        "type": "bottom_n",
        "count": 4,
    }

    assert query_plan["order_strategy"]["type"] == "measure_asc"

    assert (
        query_plan["order_strategy"]["measure"]
        in query_plan["measures"]
    )

    assert ast["order_by"]
    assert ast["order_by"][0]["direction"] == "ASC"

    normalized = normalize_sql(sql).lower()

    assert query_plan["aggregation_function"] == "SUM"
    assert "sum(pt.qty) as total_qty" in normalized
    assert "order by total_qty asc" in normalized

    assert "first 4" in normalized
    assert "first 100" not in normalized
    assert "sum(pt.qty) as total_qty" in normalized
    assert "order by total_qty asc" in normalized

def test_explicit_minimum_aggregation_is_preserved():
    query_plan, ast, sql = compile_case({
        "prompt": "minimum production quantity by factory",
    })

    assert query_plan["aggregation_function"] == "MIN"
    assert query_plan["order_strategy"]["type"] == "measure_desc"
    assert query_plan["limit_strategy"] is None

    normalized = normalize_sql(sql).lower()

    assert "order by minimum_qty desc" in normalized
    assert "min(pt.qty)" in normalized
    assert "sum(pt.qty)" not in normalized

def test_bottom_n_with_explicit_minimum_measure_preserves_min():
    query_plan, ast, sql = compile_case({
        "prompt": "bottom 4 factories by minimum production quantity",
    })

    assert query_plan["aggregation_function"] == "MIN"

    assert query_plan["limit_strategy"] == {
        "type": "bottom_n",
        "limit": 4,
    }

    assert query_plan["order_strategy"]["type"] == "measure_asc"

    normalized = normalize_sql(sql).lower()

    assert "min(pt.qty) as minimum_qty" in normalized
    assert "order by minimum_qty asc" in normalized

def test_arabic_bottom_n_with_explicit_minimum_measure_preserves_min():
    query_plan, ast, sql = compile_case({
        "prompt": "أقل 4 مصانع حسب أقل كمية إنتاج",
    })

    assert query_plan["aggregation_function"] == "MIN"

    assert query_plan["limit_strategy"] == {
        "type": "bottom_n",
        "limit": 4,
    }

    assert query_plan["order_strategy"]["type"] == "measure_asc"

    normalized = normalize_sql(sql).lower()

    assert "min(pt.qty) as minimum_qty" in normalized
    assert "order by minimum_qty asc" in normalized

def test_ambiguous_aggregation_does_not_default_to_sum():

    query_plan = build_query_plan(
        "average production and maximum sales by factory",
        TEST_PRODUCTION_SCHEMA,
    )

    assert query_plan["intent"] == "report"
    assert query_plan["aggregation_function"] is None