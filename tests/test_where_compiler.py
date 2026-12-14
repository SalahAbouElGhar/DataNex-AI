# tests/test_where_compiler.py
import pytest
from compiler.ast_compiler import (
    SQLCompilationError,
    compile_where_ast,
)

def test_compile_where_preserves_delimited_column_name():

    column = '"Employee, ""Preferred"" Name"'

    schema = {
        "tables": {
            "employee_tbl": [column]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "comparison",
                "column": column,
                "operator": "=",
                "value": 100,
            }
        ]
    }

    result = compile_where_ast(
        ast,
        schema,
        alias_map
    )

    assert result == (
        'WHERE et."Employee, ""Preferred"" Name" = 100'
    )



def test_compile_where_rejects_unknown_column():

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
        "where": [
            {
                "type": "comparison",
                "column": "unknown_column",
                "operator": "=",
                "value": 100,
            }
        ]
    }

    with pytest.raises(
        ValueError,
        match="SQL_UNKNOWN_COLUMN"
    ):
        compile_where_ast(
            ast,
            schema,
            alias_map
        )
def test_compile_where_rejects_unsupported_value_type():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "employment_status",
            ]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "comparison",
                "column": "employment_status",
                "operator": "=",
                "value": "active",
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_COMPARISON_VALUE"
    )

def test_compile_where_rejects_unsupported_operator():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "comparison",
                "column": "salary",
                "operator": "LIKE",
                "value": 100,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(ast, schema, alias_map)

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_COMPARISON_OPERATOR"
    )
def test_compile_where_rejects_unknown_node_type():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "unknown_condition",
                "column": "salary",
                "operator": "=",
                "value": 100,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(ast, schema, alias_map)

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_WHERE_NODE"
    )
def test_compile_where_rejects_unsupported_logical_operator():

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
        "where": [
            {
                "type": "logical",
                "operator": "XOR",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "salary",
                        "operator": ">",
                        "value": 1000,
                    },
                    {
                        "type": "comparison",
                        "column": "employee_id",
                        "operator": "=",
                        "value": 10,
                    },
                ],
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_LOGICAL_OPERATOR"
    )
def test_compile_where_rejects_empty_logical_conditions():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "logical",
                "operator": "AND",
                "conditions": [],
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_EMPTY_LOGICAL_CONDITIONS"
    )
def test_compile_where_rejects_unknown_nested_condition():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "logical",
                "operator": "AND",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "salary",
                        "operator": ">",
                        "value": 1000,
                    },
                    {
                        "type": "logical",
                        "operator": "OR",
                        "conditions": [
                            {
                                "type": "unknown_condition",
                                "column": "employee_id",
                                "operator": "=",
                                "value": 10,
                            }
                        ],
                    },
                ],
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(ast, schema, alias_map)

    assert exc_info.value.code == "SQL_UNSUPPORTED_WHERE_NODE"
@pytest.mark.parametrize(
    "invalid_condition",
    [
        None,
        "invalid condition",
        [],
    ]
)
def test_compile_where_rejects_invalid_nested_condition(
    invalid_condition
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
        "where": [
            {
                "type": "logical",
                "operator": "AND",
                "conditions": [
                    {
                        "type": "comparison",
                        "column": "salary",
                        "operator": ">",
                        "value": 1000,
                    },
                    invalid_condition,
                ],
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(ast, schema, alias_map)

    assert (
        exc_info.value.code
        == "SQL_INVALID_LOGICAL_CONDITION"
    )
def test_compile_where_rejects_unknown_relative_period_column():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "hire_date",
            ]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "relative_period",
                "column": "unknown_date",
                "period": "day",
                "offset": 0,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert exc_info.value.code == "SQL_UNKNOWN_COLUMN"
def test_compile_where_rejects_unsupported_relative_period():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "hire_date"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "relative_period",
                "column": "hire_date",
                "period": "week",
                "offset": 0,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_RELATIVE_PERIOD"
    )
def test_compile_where_rejects_unsupported_relative_offset():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "hire_date"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    ast = {
        "where": [
            {
                "type": "relative_period",
                "column": "hire_date",
                "period": "month",
                "offset": -5,
            }
        ]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_UNSUPPORTED_RELATIVE_OFFSET"
    )
@pytest.mark.parametrize(
    "missing_field",
    [
        "column",
        "period",
        "offset",
    ]
)
def test_compile_where_rejects_missing_relative_period_fields(
    missing_field
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "hire_date"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    node = {
        "type": "relative_period",
        "column": "hire_date",
        "period": "month",
        "offset": 0,
    }

    node.pop(missing_field)

    ast = {
        "where": [node]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(
            ast,
            schema,
            alias_map
        )

    assert (
        exc_info.value.code
        == "SQL_INVALID_RELATIVE_PERIOD"
    )
@pytest.mark.parametrize(
    "field, invalid_value",
    [
        ("column", None),
        ("column", ""),
        ("column", "   "),
        ("column", 123),
        ("period", None),
        ("period", ""),
        ("period", []),
        ("offset", None),
        ("offset", "0"),
        ("offset", 0.0),
        ("offset", True),
    ]
)
def test_compile_where_rejects_invalid_relative_period_values(
    field,
    invalid_value
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "hire_date"]
        }
    }

    alias_map = {
        "employee_tbl": "et"
    }

    node = {
        "type": "relative_period",
        "column": "hire_date",
        "period": "month",
        "offset": 0,
    }

    node[field] = invalid_value

    ast = {
        "where": [node]
    }

    with pytest.raises(SQLCompilationError) as exc_info:
        compile_where_ast(ast, schema, alias_map)

    assert (
        exc_info.value.code
        == "SQL_INVALID_RELATIVE_PERIOD"
    )