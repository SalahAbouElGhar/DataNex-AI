from context.database_context import prepare_database_context


def test_prepare_database_context_builds_column_registry():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "department_id",
                "salary"
            ],
            "department_tbl": [
                "department_id",
                "department_name"
            ]
        }
    }

    required_tables = [
        "employee_tbl",
        "department_tbl"
    ]

    relationships = [
        ("employee_tbl", "department_tbl")
    ]

    result = prepare_database_context(
        schema,
        required_tables,
        relationships
    )

    registry = result["column_registry"]

    assert "employee_tbl" in registry
    assert "department_tbl" in registry

    assert registry["employee_tbl"]["salary"] == {
        "column_name": "salary",
        "table_name": "employee_tbl",
        "table_alias": "et",
        "metadata": {}
    }

    assert registry["department_tbl"]["department_id"] == {
        "column_name": "department_id",
        "table_name": "department_tbl",
        "table_alias": "dt",
        "metadata": {}
    }

    assert result["required_tables"] == required_tables
    assert result["relationships"] == relationships

def test_prepare_database_context_preserves_existing_fields():

    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"],
            "factory_tbl": ["factory_id"]
        }
    }

    required_tables = ["prod_tbl", "factory_tbl"]
    relationships = []

    result = prepare_database_context(
        schema,
        required_tables,
        relationships
    )

    assert result["required_tables"] == required_tables
    assert result["relationships"] == relationships

    assert result["columns"] == [
        "prod_id",
        "qty",
        "factory_id"
    ]

    assert result["alias_map"] == {
        "prod_tbl": "pt",
        "factory_tbl": "ft"
    }

    assert "column_registry" in result