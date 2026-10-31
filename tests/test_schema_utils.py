from reasoning.sql_reasoning import parse_multi_table_schema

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