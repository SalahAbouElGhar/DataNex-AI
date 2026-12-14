from compiler.query_ast import build_order_by_ast

def test_build_order_by_ast_column_ascending():

    query_plan = {
        "intent": "report",
        "order_strategy": {
            "type": "column",
            "column": "factory_name",
            "direction": "ASC"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "factory_name",
            "direction": "ASC"
        }
    ]
def test_build_order_by_ast_column_descending():

    query_plan = {
        "intent": "report",
        "order_strategy": {
            "type": "column",
            "column": "factory_name",
            "direction": "DESC"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "factory_name",
            "direction": "DESC"
        }
    ]
def test_build_order_by_ast_column_defaults_to_ascending():

    query_plan = {
        "intent": "report",
        "order_strategy": {
            "type": "column",
            "column": "factory_name"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "factory_name",
            "direction": "ASC"
        }
    ]
def test_build_order_by_ast_returns_empty_list_when_strategy_is_none():

    query_plan = {
        "intent": "report",
        "order_strategy": None
    }

    assert build_order_by_ast(query_plan) == []

def test_build_order_by_ast_measure_desc():

    query_plan = {
        "intent": "report",
        "aggregation_function": "SUM",
        "order_strategy": {
            "type": "measure_desc",
            "measure": "qty"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "total_qty",
            "direction": "DESC"
        }
    ]

def test_build_order_by_ast_measure_asc():

    query_plan = {
        "intent": "report",
        "aggregation_function": "SUM",
        "order_strategy": {
            "type": "measure_asc",
            "measure": "qty"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "total_qty",
            "direction": "ASC"
        }
    ]
def test_build_order_by_ast_latest_date():

    query_plan = {
        "intent": "report",
        "order_strategy": {
            "type": "latest_date",
            "column": "prod_date"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "prod_date",
            "direction": "DESC"
        }
    ]
def test_build_order_by_ast_earliest_date():

    query_plan = {
        "intent": "report",
        "order_strategy": {
            "type": "earliest_date",
            "column": "prod_date"
        }
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "prod_date",
            "direction": "ASC"
        }
    ]
def test_build_order_by_ast_raw_without_strategy():

    query_plan = {
        "intent": "raw",
        "order_strategy": None,
        "dimensions": [
            "factory_id",
            "prod_date",
            "prod_id"
        ],
        "date_columns": [
            "prod_date"
        ]
    }

    assert build_order_by_ast(query_plan) == [
        {
            "column": "factory_id",
            "direction": "ASC"
        },
        {
            "column": "prod_id",
            "direction": "ASC"
        }
    ]