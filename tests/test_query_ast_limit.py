import pytest

from compiler.query_ast import build_limit_ast


def test_build_limit_ast_returns_none_when_limit_not_requested():

    assert build_limit_ast({}) is None

    assert build_limit_ast({
        "limit_strategy": None
    }) is None


def test_build_limit_ast_builds_valid_limit_node():

    query_plan = {
        "limit_strategy": {
            "type": "top_n",
            "limit": 10,
        }
    }

    assert build_limit_ast(query_plan) == {
        "type": "top_n",
        "count": 10,
    }


@pytest.mark.parametrize(
    "limit_strategy",
    [
        {},
        [],
        "top_n",
        False,
        {"type": "top_n"},
        {"limit": 10},
    ]
)
def test_build_limit_ast_rejects_invalid_strategy(limit_strategy):

    query_plan = {
        "limit_strategy": limit_strategy
    }

    with pytest.raises(ValueError):
        build_limit_ast(query_plan)