import pytest

from compiler.ast_compiler import (
    SQLCompilationError,
    compile_limit_ast,
)


def test_compile_limit_returns_empty_when_no_limit():

    ast = {"limit": None}

    result = compile_limit_ast(ast)

    assert result == ""


def test_compile_limit_rejects_unsupported_limit_type():

    ast = {
        "limit": {
            "type": "unknown_limit",
            "count": 10,
        }
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_limit_ast(ast)

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_LIMIT_TYPE"
    )
@pytest.mark.parametrize(
    "limit_node",
    [
        {"type": "top_n"},
        {"count": 10},
    ]
)
def test_compile_limit_rejects_incomplete_limit_node(limit_node):

    ast = {
        "limit": limit_node
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_limit_ast(ast)

    assert (
        exc_info.value.code
        == "SQL_INVALID_LIMIT_NODE"
    )
@pytest.mark.parametrize(
    "invalid_count",
    [
        0,
        -5,
        "10",
        None,
        True,
        10.0,
    ]
)
def test_compile_limit_rejects_invalid_count(invalid_count):

    ast = {
        "limit": {
            "type": "top_n",
            "count": invalid_count,
        }
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_limit_ast(ast)

    assert (
        exc_info.value.code
        == "SQL_INVALID_LIMIT_COUNT"
    )
@pytest.mark.parametrize(
    "count",
    [1, 10, 100]
)
def test_compile_limit_accepts_positive_integer_count(count):

    ast = {
        "limit": {
            "type": "top_n",
            "count": count,
        }
    }

    assert compile_limit_ast(ast) == f"FIRST {count}"