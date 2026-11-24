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