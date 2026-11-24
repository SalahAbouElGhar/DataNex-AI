import pytest

from reasoning.sql_reasoning import (
    SchemaValidationError,
    get_default_table,
    prepare_query_context,
)

def test_get_default_table_returns_empty_list_for_empty_schema():

    schema = {"tables": {}}

    result = get_default_table(schema)

    assert result == []

def test_prepare_query_context_rejects_empty_schema():

    schema = {"tables": {}}

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب لكل قسم",
            schema,
            {}
        )

    assert exc_info.value.code == "SCHEMA_NO_VALID_TABLES"

def test_prepare_query_context_rejects_table_without_columns():

    schema = {
        "tables": {
            "employee_tbl": []
        }
    }

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب لكل قسم",
            schema,
            {}
        )

    assert exc_info.value.code == "SCHEMA_TABLE_WITHOUT_COLUMNS"

def test_prepare_query_context_rejects_blank_column_names():

    schema = {
        "tables": {
            "employee_tbl": ["", "   ", "\n"]
        }
    }

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب لكل قسم",
            schema,
            {}
        )

    assert exc_info.value.code == "SCHEMA_TABLE_WITHOUT_COLUMNS"

def test_prepare_query_context_rejects_mixed_valid_and_empty_tables():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
            "department_tbl": []
        }
    }

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب لكل قسم",
            schema,
            {}
        )

    assert exc_info.value.code == "SCHEMA_TABLE_WITHOUT_COLUMNS"

@pytest.mark.parametrize(
    "schema",
    [
        None,
        {},
        {"tables": None},
        {"tables": []},
        {"tables": "employee_tbl"},
    ]
)
def test_prepare_query_context_rejects_invalid_tables_structure(schema):

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب لكل قسم",
            schema,
            {}
        )

    assert exc_info.value.code == "SCHEMA_NO_VALID_TABLES"

def test_get_default_table_returns_first_table():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
            "department_tbl": ["department_id", "department_name"]
        }
    }

    result = get_default_table(schema)

    assert result == ["employee_tbl"]