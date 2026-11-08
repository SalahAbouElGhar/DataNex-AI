import pytest

from compiler.ast_compiler import (
    SQLCompilationError,
    compile_having_ast,
)


def test_compile_having_rejects_unknown_column():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "salary",
            ]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [
            {
                "function": "SUM",
                "column": "unknown_column",
                "operator": ">",
                "value": 1000,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert exc_info.value.code == "SQL_UNKNOWN_COLUMN"
def test_compile_having_rejects_missing_alias():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "salary",
            ]
        }
    }

    # Alias is intentionally missing.
    alias_map = {}

    ast = {
        "having": [
            {
                "function": "SUM",
                "column": "salary",
                "operator": ">",
                "value": 1000,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert exc_info.value.code == "SQL_ALIAS_NOT_FOUND"
@pytest.mark.parametrize(
    "missing_field",
    [
        "column",
        "function",
        "operator",
        "value",
    ]
)
def test_compile_having_rejects_incomplete_condition(
    missing_field
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    condition = {
        "function": "SUM",
        "column": "salary",
        "operator": ">",
        "value": 1000,
    }

    condition.pop(missing_field)

    ast = {
        "having": [condition]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_INVALID_HAVING_CONDITION"
    )
def test_compile_having_rejects_unsupported_function():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [
            {
                "function": "UNKNOWN_FUNC",
                "column": "salary",
                "operator": ">",
                "value": 1000,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_HAVING_FUNCTION"
    )
def test_compile_having_rejects_unsupported_operator():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [
            {
                "function": "SUM",
                "column": "salary",
                "operator": "UNKNOWN_OP",
                "value": 1000,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_HAVING_OPERATOR"
    )
@pytest.mark.parametrize(
    "invalid_value",
    [
        None,
        "1000",
        "1000 OR 1=1",
        True,
        [],
        float("nan"),
        float("inf"),
        float("-inf"),
    ]
)
def test_compile_having_rejects_invalid_value(invalid_value):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [
            {
                "function": "SUM",
                "column": "salary",
                "operator": ">",
                "value": invalid_value,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_INVALID_HAVING_VALUE"
    )
@pytest.mark.parametrize(
    "valid_value",
    [0, 1000, -100, 10.5]
)
def test_compile_having_accepts_numeric_values(valid_value):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [
            {
                "function": "SUM",
                "column": "salary",
                "operator": ">",
                "value": valid_value,
            }
        ]
    }

    result = compile_having_ast(ast, schema, alias_map)

    assert str(valid_value) in result
@pytest.mark.parametrize(
    "invalid_having",
    [
        {},
        "invalid",
        123,
    ]
)
def test_compile_having_rejects_invalid_having_collection(
    invalid_having
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": invalid_having
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_INVALID_HAVING_NODE_LIST"
    )
@pytest.mark.parametrize(
    "invalid_node",
    [
        None,
        "invalid",
        [],
        123,
        {},
    ]
)
def test_compile_having_rejects_invalid_nodes(invalid_node):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "having": [invalid_node]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_having_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_INVALID_HAVING_CONDITION"
    )