import pytest

from compiler.query_ast import build_having_ast


def test_build_having_ast_returns_empty_list_when_condition_is_none():

    query_plan = {
        "having_condition": None
    }

    assert build_having_ast(query_plan) == []


def test_build_having_ast_wraps_valid_condition():

    condition = {
        "function": "SUM",
        "column": "qty",
        "operator": ">",
        "value": 1000,
    }

    query_plan = {
        "having_condition": condition
    }

    assert build_having_ast(query_plan) == [condition]


@pytest.mark.parametrize(
    "invalid_condition",
    [
        {},
        False,
        "",
        [],
    ]
)
def test_build_having_ast_preserves_invalid_condition_for_validation(
    invalid_condition
):

    query_plan = {
        "having_condition": invalid_condition
    }

    assert build_having_ast(query_plan) == [invalid_condition]
def test_build_having_ast_returns_empty_list_when_key_is_missing():

    assert build_having_ast({}) == []