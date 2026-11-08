import pytest

from reasoning.sql_reasoning import (
    SchemaValidationError,
    parse_multi_table_schema,
)

def test_parse_multi_table_schema_with_table_name_and_column_names():

    raw_schema = """
    table name employee_tbl
    column names employee_id, employee_name, department_id,
    salary, hire_date, employment_status
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            "employee_name",
            "department_id",
            "salary",
            "hire_date",
            "employment_status",
        ]
    }

def test_parse_multi_table_schema_with_multiple_tables():

    raw_schema = """
    table name employee_tbl
    column names employee_id, employee_name, department_id, salary

    table name department_tbl
    column names department_id, department_name
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            "employee_name",
            "department_id",
            "salary",
        ],
        "department_tbl": [
            "department_id",
            "department_name",
        ],
    }

def test_parser_preserves_table_without_column_section():

    raw_schema = """
    table name employee_tbl
    column names employee_id, salary

    table name department_tbl
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": ["employee_id", "salary"],
        "department_tbl": [],
    }
def test_parser_rejects_duplicate_table_names():

    raw_schema = """
    table name employee_tbl
    column names employee_id, salary

    table name employee_tbl
    column names employee_name
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert exc_info.value.code == "SCHEMA_DUPLICATE_TABLE"

def test_parser_rejects_malformed_table_definition():

    raw_schema = """
    table name employee_tbl
    column names employee_id, salary

    table name
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert exc_info.value.code == "SCHEMA_INVALID_TABLE_DEFINITION"

def test_parser_preserves_column_named_table():

    raw_schema = """
    table name employee_tbl
    column names employee_id, table, salary
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            "table",
            "salary",
        ]
    }

def test_parser_preserves_table_column_on_separate_line():

    raw_schema = """
    table name employee_tbl
    column names
    employee_id
    table
    salary
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            "table",
            "salary",
        ]
    }

def test_parser_rejects_duplicate_column_names():

    raw_schema = """
    table name employee_tbl
    column names employee_id, salary, SALARY
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert exc_info.value.code == "SCHEMA_DUPLICATE_COLUMN"

def test_parser_preserves_case_in_delimited_column_names():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "EmployeeName", salary
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            '"EmployeeName"',
            "salary",
        ]
    }

def test_parser_preserves_comma_inside_delimited_column_name():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "Employee, Name", salary
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            '"Employee, Name"',
            "salary",
        ]
    }


def test_parser_rejects_unclosed_delimited_column_name():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "Employee, Name, salary
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert exc_info.value.code == "SCHEMA_INVALID_COLUMN_DEFINITION"

def test_parser_preserves_escaped_quotes_inside_delimited_column_name():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "Employee, ""Preferred"" Name", salary
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            "employee_id",
            '"Employee, ""Preferred"" Name"',
            "salary",
        ]
    }
def test_parser_treats_case_sensitive_delimited_columns_as_distinct():

    raw_schema = """
    table name employee_tbl
    column names "EmployeeName", "employeename"
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"] == {
        "employee_tbl": [
            '"EmployeeName"',
            '"employeename"',
        ]
    }