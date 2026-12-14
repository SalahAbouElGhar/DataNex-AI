# tests/test_ast_compiler.py
import pytest

from tests.data.test_cases import AST_COMPILER_TEST_CASES

from compiler.ast_compiler import (
    compile_sql_ast,
    compile_where_ast,
    compile_order_by_ast,
    )
#-----------------------------------------------
#RAW_SCHEMA = """
#table name prod_tbl
#column names
#factory_id
#prod_id
#prod_date
#qty
#"""

#SCHEMA = parse_multi_table_schema(RAW_SCHEMA)
#print("SCHEMA = " ,SCHEMA)
#-----------------------------------------------
def normalize_sql(sql):
    """
    Normalize SQL before comparison.
    """

    if sql is None:
        return ""

    lines = []

    for line in sql.splitlines():

        line = line.strip()

        if line:

            lines.append(line)

    return "\n".join(lines)
#-----------------------------------------------

def compile_case(case):

    input_data = case["input"]
#    print("ALISS MAP = ",input_data["alias_map"])
    return compile_sql_ast(
        input_data["ast"],
        input_data["schema"],
        input_data["alias_map"]
    )
#-----------------------------------------------

@pytest.mark.parametrize(
    "case",
    AST_COMPILER_TEST_CASES,
    ids=[case["name"] for case in AST_COMPILER_TEST_CASES]
)
#-----------------------------------------------
def test_ast_compiler(case):

    sql = compile_case(case)

#    print("\nGenerated SQL:")
#    print(sql)

    expected_sql = case["expected"]["sql"]

    if expected_sql is None:
        pytest.skip(
            "Golden SQL has not been approved yet."
        )

    assert ( normalize_sql(sql) ==  normalize_sql(expected_sql) )
#-----------------------------------------------
def test_compile_where_ast_logical_and():

    case = next(
        case for case in AST_COMPILER_TEST_CASES
        if case["name"] == "Raw Select - Numeric Comparison"
    )

    schema = case["input"]["schema"]
    alias_map = case["input"]["alias_map"]

    ast = {
        "where": [
            {
                "type": "logical",
                "operator": "AND",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "qty",
                        "operator": ">",
                        "value": 1000,
                    },
                    {
                        "type": "comparison",
                        "column": "qty",
                        "operator": "<",
                        "value": 5000,
                    },
                ],
            }
        ]
    }

    result = compile_where_ast(ast, schema, alias_map)

    assert result == "WHERE (pt.qty > 1000 AND pt.qty < 5000)"


def test_compile_where_ast_logical_or():
    case = next(
        case for case in AST_COMPILER_TEST_CASES
        if case["name"] == "Raw Select - Numeric Comparison"
    )

    schema = case["input"]["schema"]
    alias_map = case["input"]["alias_map"]

    ast = {
        "where": [
            {
                "type": "logical",
                "operator": "OR",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "qty",
                        "operator": ">",
                        "value": 1000,
                    },
                    {
                        "type": "comparison",
                        "column": "qty",
                        "operator": "<",
                        "value": 100,
                    },
                ],
            }
        ]
    }

    result = compile_where_ast(ast, schema, alias_map)

    assert result == (
        "WHERE (pt.qty > 1000 OR pt.qty < 100)"
    )

def test_compile_where_ast_mixed_and_or():
    case = next(
        case for case in AST_COMPILER_TEST_CASES
        if case["name"] == "Raw Select - Numeric Comparison"
    )

    schema = case["input"]["schema"]
    alias_map = case["input"]["alias_map"]

    ast = {
        "where": [
            {
                "type": "logical",
                "operator": "OR",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "qty",
                        "operator": ">",
                        "value": 1000,
                    },
                    {
                        "type": "logical",
                        "operator": "AND",
                        "conditions": [
                            {
                                "type": "comparison",
                                "column": "qty",
                                "operator": ">=",
                                "value": 500,
                            },
                            {
                                "type": "comparison",
                                "column": "qty",
                                "operator": "<",
                                "value": 100,
                            },
                        ],
                    },
                ],
            }
        ]
    }

    result = compile_where_ast(ast, schema, alias_map)

    assert result == (
        "WHERE (pt.qty > 1000 OR "
        "(pt.qty >= 500 AND pt.qty < 100))"
    )


@pytest.mark.parametrize(
    ("period", "offset", "expected_sql"),
    [
        (
            "month",
            0,
            (
                "pt.prod_date >= MDY(MONTH(TODAY), 1, YEAR(TODAY)) "
                "AND pt.prod_date < "
                "ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), 1)"
            ),
        ),
        (
            "month",
            -1,
            (
                "pt.prod_date >= "
                "ADD_MONTHS(MDY(MONTH(TODAY), 1, YEAR(TODAY)), -1) "
                "AND pt.prod_date < MDY(MONTH(TODAY), 1, YEAR(TODAY))"
            ),
        ),
        (
            "year",
            0,
            (
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY)) "
                "AND pt.prod_date < MDY(1, 1, YEAR(TODAY) + 1)"
            ),
        ),
        (
            "year",
            -1,
            (
                "pt.prod_date >= MDY(1, 1, YEAR(TODAY) - 1) "
                "AND pt.prod_date < MDY(1, 1, YEAR(TODAY))"
            ),
        ),
    ],
)
def test_compile_where_ast_calendar_periods(
    period,
    offset,
    expected_sql,
):
    test_case = next(
        case
        for case in AST_COMPILER_TEST_CASES
        if case["name"] == "Raw Select - Numeric Comparison"
    )

    schema = test_case["input"]["schema"]
    alias_map = test_case["input"]["alias_map"]

    ast = {
        "where": [
            {
                "type": "relative_period",
                "column": "prod_date",
                "period": period,
                "offset": offset,
                "range_type": "calendar",
            }
        ]
    }

    result = compile_where_ast(ast, schema, alias_map)

    assert expected_sql in result

def test_compile_order_by_ast_column():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ]
        }
    }

    alias_map = {
        "prod_tbl": "pt"
    }

    ast = {
        "order_by": [
            {
                "column": "factory_id",
                "direction": "ASC"
            }
        ]
    }

    result = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    assert result == "ORDER BY\n  pt.factory_id ASC"

def test_compile_order_by_ast_aggregation_alias():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ]
        }
    }

    alias_map = {
        "prod_tbl": "pt"
    }

    ast = {
        "order_by": [
            {
                "column": "total_qty",
                "direction": "DESC"
            }
        ]
    }

    result = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    assert result == "ORDER BY\n  total_qty DESC"

def test_compile_order_by_ast_multiple_columns():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ]
        }
    }

    alias_map = {
        "prod_tbl": "pt"
    }

    ast = {
        "order_by": [
            {
                "column": "factory_id",
                "direction": "ASC"
            },
            {
                "column": "total_qty",
                "direction": "DESC"
            }
        ]
    }

    result = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    assert result == (
        "ORDER BY\n"
        "  pt.factory_id ASC,\n"
        "  total_qty DESC"
    )
def test_compile_order_by_ast_empty():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ]
        }
    }

    alias_map = {
        "prod_tbl": "pt"
    }

    ast = {
        "order_by": []
    }

    result = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    assert result == ""
def test_compile_order_by_ast_missing_table_alias():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ]
        }
    }

    alias_map = {}

    ast = {
        "order_by": [
            {
                "column": "factory_id",
                "direction": "ASC"
            }
        ]
    }

    result = compile_order_by_ast(
        ast,
        schema,
        alias_map
    )

    assert result == "ORDER BY\n  factory_id ASC"
