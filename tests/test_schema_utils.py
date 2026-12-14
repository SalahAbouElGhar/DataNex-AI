import pytest
from schema.schema_utils import (
   extract_all_columns,
   get_column_owner ,
   get_columns_for_tables,
   build_aggregation_alias,
   is_relationship_column,
   strip_relationship_suffix,
   extract_relationship_columns,
   extract_id_columns,
   is_display_column,
   strip_display_suffix,
   extract_display_columns,
   build_semantic_targets,
   build_display_targets,
   build_alias_map,
   extract_date_columns,
   build_column_registry,
   build_database_schema_registry,
   extract_date_columns_from_registry,

   )
from core.config import DATE_COLUMN_KEYWORDS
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

def test_parse_multi_table_schema_ignores_empty_columns():

    schema_text = """
    table name employee_tbl
    column names employee_id,,salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "salary"
            ]
        }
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
def test_parser_returns_empty_schema_for_empty_input():
    result = parse_multi_table_schema("")

    assert result == {"tables": {}}


def test_parser_returns_empty_schema_when_no_table_definition():
    raw_schema = "This is ordinary text without table definitions."

    result = parse_multi_table_schema(raw_schema)

    assert result == {"tables": {}}
def test_parser_accepts_valid_column_identifiers():

    raw_schema = """
    table name employee_tbl
    column names employee_id, salary2, "Employee Name", "Order, Number"
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"]["employee_tbl"] == [
        "employee_id",
        "salary2",
        '"Employee Name"',
        '"Order, Number"',
    ]
@pytest.mark.parametrize(
    "column",
    [
        "employee-id",
        "123salary",
        "employee id",
        '""',
    ]
)
def test_parser_rejects_invalid_column_identifiers(column):

    raw_schema = f"""
    table name employee_tbl
    column names {column}
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert (
        exc_info.value.code
        == "SCHEMA_INVALID_COLUMN_DEFINITION"
    )

# ======================================================
# Schema Utilities Tests
# ======================================================

def test_extract_all_columns_from_multiple_tables():
    schema = {
        "tables": {
            "factory_tbl": ["factory_id", "factory_name"],
            "prod_tbl": ["prod_id", "factory_id", "qty"],
        }
    }

    result = extract_all_columns(schema)

    assert set(result) == {
        "factory_id",
        "factory_name",
        "prod_id",
        "qty",
    }


def test_extract_all_columns_returns_empty_list_for_empty_tables():
    schema = {
        "tables": {}
    }

    assert extract_all_columns(schema) == []


def test_extract_all_columns_removes_duplicate_columns():
    schema = {
        "tables": {
            "table_a": ["id", "name"],
            "table_b": ["id", "qty"],
        }
    }

    result = extract_all_columns(schema)

    assert len(result) == len(set(result))
    assert set(result) == {"id", "name", "qty"}


def test_extract_all_columns_with_single_table():
    schema = {
        "tables": {
            "factory_tbl": ["factory_id", "factory_name"],
        }
    }

    result = extract_all_columns(schema)

    assert set(result) == {
        "factory_id",
        "factory_name",
    }
def test_get_column_owner_returns_table_name():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"],
            "factory_tbl": ["factory_id"]
        }
    }

    result = get_column_owner("qty", schema)

    assert result == "prod_tbl"


def test_get_column_owner_returns_none_when_column_not_found():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"]
        }
    }

    result = get_column_owner("salary", schema)

    assert result is None


def test_get_column_owner_returns_none_when_tables_are_empty():
    schema = {
        "tables": {}
    }

    result = get_column_owner("qty", schema)

    assert result is None
def test_get_columns_for_tables_returns_columns_from_required_tables():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"],
            "factory_tbl": ["factory_id", "factory_name"],
            "employee_tbl": ["employee_id"]
        }
    }

    result = get_columns_for_tables(
        schema,
        ["prod_tbl", "factory_tbl"]
    )

    assert result == [
        "prod_id",
        "qty",
        "factory_id",
        "factory_name"
    ]


def test_get_columns_for_tables_returns_empty_list_when_no_tables_requested():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"]
        }
    }

    result = get_columns_for_tables(schema, [])

    assert result == []


def test_get_columns_for_tables_ignores_unknown_tables():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"]
        }
    }

    result = get_columns_for_tables(
        schema,
        ["unknown_tbl"]
    )

    assert result == []


def test_get_columns_for_tables_removes_duplicate_columns():
    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "factory_id"],
            "factory_tbl": ["factory_id", "factory_name"]
        }
    }

    result = get_columns_for_tables(
        schema,
        ["prod_tbl", "factory_tbl"]
    )

    assert result == [
        "prod_id",
        "factory_id",
        "factory_name"
    ]
def test_build_aggregation_alias_for_sum():
    assert build_aggregation_alias("SUM", "qty") == "total_qty"


def test_build_aggregation_alias_for_avg():
    assert build_aggregation_alias("AVG", "qty") == "average_qty"


def test_build_aggregation_alias_for_max():
    assert build_aggregation_alias("MAX", "qty") == "maximum_qty"


def test_build_aggregation_alias_for_min():
    assert build_aggregation_alias("MIN", "qty") == "minimum_qty"


def test_build_aggregation_alias_for_count_rows():
    query_plan = {
        "count_target": {"type": "rows"}
    }

    result = build_aggregation_alias(
        "COUNT",
        "qty",
        query_plan
    )

    assert result == "row_count"


def test_build_aggregation_alias_for_count_distinct():
    query_plan = {
        "count_target": {
            "type": "distinct",
            "column": "prod_id"
        }
    }

    result = build_aggregation_alias(
        "COUNT",
        "prod_id",
        query_plan
    )

    assert result == "prod_count"
def test_build_aggregation_alias_returns_measure_when_function_is_none():
    result = build_aggregation_alias(None, "qty")

    assert result == "qty"
@pytest.mark.parametrize(
    "column",
    [
        "factory_id",
        "product_num",
        "employee_no",
        "department_code",
        "factory_cod",
    ],
)
def test_is_relationship_column_returns_true(column):
    assert is_relationship_column(column) is True


@pytest.mark.parametrize(
    "column",
    [
        "quantity",
        "production_date",
        "factory_name",
    ],
)
def test_is_relationship_column_returns_false(column):
    assert is_relationship_column(column) is False


def test_is_relationship_column_is_case_insensitive():
    assert is_relationship_column("FACTORY_ID") is True

@pytest.mark.parametrize(
    ("column", "expected"),
    [
        ("factory_id", "factory"),
        ("product_num", "product"),
        ("employee_no", "employee"),
        ("department_code", "department"),
        ("factory_cod", "factory"),
    ],
)
def test_strip_relationship_suffix_removes_suffix(column, expected):
    assert strip_relationship_suffix(column) == expected


def test_strip_relationship_suffix_returns_original_without_suffix():
    assert strip_relationship_suffix("factory_name") == "factory_name"


def test_strip_relationship_suffix_is_case_insensitive():
    assert strip_relationship_suffix("FACTORY_ID") == "factory"

def test_extract_relationship_columns_returns_matching_columns():
    columns = [
        "factory_id",
        "prod_date",
        "product_num",
        "quantity",
        "employee_no",
    ]

    result = extract_relationship_columns(columns)

    assert result == [
        "factory_id",
        "product_num",
        "employee_no",
    ]


def test_extract_relationship_columns_returns_empty_list_for_no_matches():
    columns = [
        "prod_date",
        "quantity",
        "factory_name",
    ]

    assert extract_relationship_columns(columns) == []


def test_extract_relationship_columns_returns_empty_list_for_empty_input():
    assert extract_relationship_columns([]) == []


def test_extract_relationship_columns_preserves_input_order():
    columns = [
        "employee_no",
        "factory_id",
        "product_num",
    ]

    assert extract_relationship_columns(columns) == columns
def test_extract_id_columns_returns_relationship_columns():
    columns = [
        "factory_id",
        "prod_date",
        "product_num",
        "quantity",
    ]

    result = extract_id_columns(columns)

    assert result == [
        "factory_id",
        "product_num",
    ]


def test_extract_id_columns_returns_empty_list_when_no_matches():
    assert extract_id_columns(["prod_date", "quantity"]) == []

@pytest.mark.parametrize(
    "column",
    [
        "factory_name",
        "product_desc",
        "report_title",
        "description_text",
        "status_label",
    ],
)
def test_is_display_column_returns_true(column):
    assert is_display_column(column) is True


@pytest.mark.parametrize(
    "column",
    [
        "factory_id",
        "prod_date",
        "quantity",
    ],
)
def test_is_display_column_returns_false(column):
    assert is_display_column(column) is False


def test_is_display_column_is_case_insensitive():
    assert is_display_column("FACTORY_NAME") is True
@pytest.mark.parametrize(
    ("column", "expected"),
    [
        ("factory_name", "factory"),
        ("product_desc", "product"),
        ("report_title", "report"),
        ("description_text", "description"),
        ("status_label", "status"),
    ],
)
def test_strip_display_suffix_removes_suffix(column, expected):
    assert strip_display_suffix(column) == expected


def test_strip_display_suffix_returns_original_without_suffix():
    assert strip_display_suffix("quantity") == "quantity"


def test_strip_display_suffix_is_case_insensitive():
    assert strip_display_suffix("FACTORY_NAME") == "factory"
def test_extract_display_columns_returns_matching_columns():
    columns = [
        "factory_id",
        "factory_name",
        "prod_desc",
        "prod_qty",
        "product_title",
        "status_label",
    ]

    result = extract_display_columns(columns)

    assert result == [
        "factory_name",
        "prod_desc",
        "product_title",
        "status_label",
    ]


def test_extract_display_columns_returns_empty_list_when_no_matches():
    columns = ["factory_id", "prod_qty", "prod_date"]

    result = extract_display_columns(columns)

    assert result == []


def test_extract_display_columns_returns_empty_list_for_empty_input():
    assert extract_display_columns([]) == []


def test_extract_display_columns_preserves_input_order():
    columns = ["prod_desc", "factory_name", "product_title"]

    result = extract_display_columns(columns)

    assert result == columns
def test_build_semantic_targets_returns_configured_entities():
    domain_config = {
        "semantic_entities": {
            "factory": ["factory_id"],
            "product": ["prod_id"],
        }
    }

    result = build_semantic_targets(domain_config)

    assert result == domain_config["semantic_entities"]


def test_build_semantic_targets_returns_empty_dict_when_key_missing():
    result = build_semantic_targets({})

    assert result == {}


def test_build_semantic_targets_returns_empty_dict_for_empty_config():
    result = build_semantic_targets(None)

    assert result == {}


def test_build_semantic_targets_returns_independent_copy():
    domain_config = {
        "semantic_entities": {
            "factory": ["factory_id"],
        }
    }

    result = build_semantic_targets(domain_config)

    assert result is not domain_config["semantic_entities"]

    result["product"] = ["prod_id"]

    assert "product" not in domain_config["semantic_entities"]
def test_build_display_targets_returns_configured_entities():
    domain_config = {
        "display_entities": {
            "factory": "factory_name",
            "product": "prod_desc",
        }
    }

    result = build_display_targets(domain_config)

    assert result == domain_config["display_entities"]


def test_build_display_targets_returns_empty_dict_when_key_missing():
    result = build_display_targets({})

    assert result == {}


def test_build_display_targets_returns_empty_dict_for_empty_config():
    result = build_display_targets(None)

    assert result == {}


def test_build_display_targets_returns_independent_copy():
    domain_config = {
        "display_entities": {
            "factory": "factory_name",
        }
    }

    result = build_display_targets(domain_config)

    assert result is not domain_config["display_entities"]

    result["product"] = "prod_desc"

    assert "product" not in domain_config["display_entities"]
def test_build_alias_map_returns_aliases_for_tables():
    required_tables = [
        "prod_tbl",
        "factory_tbl",
        "product_tbl",
    ]

    result = build_alias_map(required_tables)

    assert result == {
        "prod_tbl": "pt",
        "factory_tbl": "ft",
        "product_tbl": "pt1",
    }


def test_build_alias_map_returns_empty_dict_for_empty_input():
    assert build_alias_map([]) == {}


def test_build_alias_map_handles_duplicate_aliases():
    required_tables = [
        "prod_tbl",
        "product_tbl",
        "purchase_tbl",
    ]

    result = build_alias_map(required_tables)

    assert result == {
        "prod_tbl": "pt",
        "product_tbl": "pt1",
        "purchase_tbl": "pt2",
    }


def test_build_alias_map_preserves_table_order():
    required_tables = [
        "factory_tbl",
        "prod_tbl",
        "customer_tbl",
    ]

    result = build_alias_map(required_tables)

    assert list(result.keys()) == required_tables


def test_build_alias_map_handles_single_table():
    result = build_alias_map(["prod_tbl"])

    assert result == {
        "prod_tbl": "pt",
    }
def test_extract_date_columns_returns_matching_columns():
    columns = [
        "factory_id",
        "prod_date",
        "created_at",
        "qty",
        "hire_date",
    ]

    result = extract_date_columns(columns)

    expected = [
        col
        for col in columns
        if any(
            keyword in col.lower()
            for keyword in DATE_COLUMN_KEYWORDS
        )
    ]

    assert result == expected
    assert "factory_id" not in result
    assert "qty" not in result


def test_extract_date_columns_returns_empty_list_when_no_matches():
    columns = [
        "factory_id",
        "prod_qty",
        "product_name",
    ]

    assert extract_date_columns(columns) == []


def test_extract_date_columns_returns_empty_list_for_empty_input():
    assert extract_date_columns([]) == []


def test_extract_date_columns_handles_uppercase_columns():
    columns = [
        "PROD_DATE",
        "CREATED_AT",
        "FACTORY_ID",
    ]

    result = extract_date_columns(columns)

    expected = [
        col
        for col in columns
        if any(
            keyword in col.lower()
            for keyword in DATE_COLUMN_KEYWORDS
        )
    ]

    assert result == expected

def test_build_column_registry_for_single_table():

    schema = {
        "tables": {
            "prod_tbl": [
                "prod_id",
                "qty"
            ]
        }
    }

    required_tables = ["prod_tbl"]

    alias_map = {
        "prod_tbl": "pt"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert result == {
        "prod_tbl": {
            "prod_id": {
                "column_name": "prod_id",
                "table_name": "prod_tbl",
                "table_alias": "pt",
                "metadata": {}
            },
            "qty": {
                "column_name": "qty",
                "table_name": "prod_tbl",
                "table_alias": "pt",
                "metadata": {}
            }
        }
    }

def test_build_column_registry_keeps_table_with_empty_columns():

    schema = {
        "tables": {
            "employee_tbl": []
        }
    }

    required_tables = ["employee_tbl"]

    alias_map = {
        "employee_tbl": "et"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert result == {
        "employee_tbl": {}
    }

def test_build_column_registry_keeps_duplicate_columns_per_table():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "department_id"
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

    alias_map = {
        "employee_tbl": "et",
        "department_tbl": "dt"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert result["employee_tbl"]["department_id"] == {
        "column_name": "department_id",
        "table_name": "employee_tbl",
        "table_alias": "et",
        "metadata": {}
    }

    assert result["department_tbl"]["department_id"] == {
        "column_name": "department_id",
        "table_name": "department_tbl",
        "table_alias": "dt",
        "metadata": {}
    }

def test_build_column_registry_ignores_unrequired_tables():

    schema = {
        "tables": {
            "prod_tbl": [
                "prod_id",
                "qty"
            ],
            "factory_tbl": [
                "factory_id",
                "factory_name"
            ],
            "employee_tbl": [
                "employee_id"
            ]
        }
    }

    required_tables = ["prod_tbl"]

    alias_map = {
        "prod_tbl": "pt"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert list(result.keys()) == ["prod_tbl"]

    assert result["prod_tbl"] == {
        "prod_id": {
            "column_name": "prod_id",
            "table_name": "prod_tbl",
            "table_alias": "pt",
            "metadata": {}
        },
        "qty": {
            "column_name": "qty",
            "table_name": "prod_tbl",
            "table_alias": "pt",
            "metadata": {}
        }
    }


def test_build_column_registry_preserves_table_and_column_order():

    schema = {
        "tables": {
            "factory_tbl": [
                "factory_id",
                "factory_name"
            ],
            "prod_tbl": [
                "prod_id",
                "qty"
            ]
        }
    }

    required_tables = [
        "prod_tbl",
        "factory_tbl"
    ]

    alias_map = {
        "prod_tbl": "pt",
        "factory_tbl": "ft"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert list(result.keys()) == [
        "prod_tbl",
        "factory_tbl"
    ]

    assert list(result["prod_tbl"].keys()) == [
        "prod_id",
        "qty"
    ]

    assert list(result["factory_tbl"].keys()) == [
        "factory_id",
        "factory_name"
    ]

def test_build_column_registry_assigns_correct_table_alias():

    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"],
            "factory_tbl": ["factory_id"]
        }
    }

    required_tables = [
        "prod_tbl",
        "factory_tbl"
    ]

    alias_map = {
        "prod_tbl": "pt",
        "factory_tbl": "ft"
    }

    result = build_column_registry(
        schema,
        required_tables,
        alias_map
    )

    assert result["prod_tbl"]["prod_id"]["table_alias"] == "pt"
    assert result["prod_tbl"]["qty"]["table_alias"] == "pt"

    assert result["factory_tbl"]["factory_id"]["table_alias"] == "ft"

def test_build_column_registry_returns_empty_dict_for_empty_required_tables():

    schema = {
        "tables": {
            "prod_tbl": ["prod_id", "qty"]
        }
    }

    result = build_column_registry(
        schema,
        [],
        {"prod_tbl": "pt"}
    )

    assert result == {}
@pytest.mark.parametrize(
    "table_name",
    [
        "123employee",
        "employee-table",
        "employee table",
        "employee@db",
    ]
)
def test_parse_multi_table_schema_rejects_invalid_table_names(table_name):

    schema_text = f"""
    table name {table_name}
    column names employee_id, salary
    """

    with pytest.raises(SchemaValidationError):
        parse_multi_table_schema(schema_text)

@pytest.mark.parametrize(
    "table_name",
    [
        "employee",
        "_employee",
        "employee_tbl",
        "Employee2026",
    ]
)

def test_parse_multi_table_schema_accepts_valid_table_names(table_name):

    schema_text = f"""
    table name {table_name}
    column names employee_id, salary
    """

    result = parse_multi_table_schema(schema_text)

    assert table_name.lower() in result["tables"]

def test_parse_multi_table_schema_accepts_quoted_table_name():

    schema_text = """
    table name "EmployeeData"
    column names employee_id, salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            '"EmployeeData"': [
                "employee_id",
                "salary"
            ]
        }
    }

def test_parse_multi_table_schema_rejects_empty_quoted_table_name():

    schema_text = """
    table name ""
    column names employee_id, salary
    """

    with pytest.raises(SchemaValidationError):
        parse_multi_table_schema(schema_text)

def test_parse_multi_table_schema_preserves_escaped_quotes_in_table_name():

    schema_text = """
    table name "Employee""Data"
    column names employee_id, salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            '"Employee""Data"': [
                "employee_id",
                "salary"
            ]
        }
    }
def test_parse_multi_table_schema_rejects_unterminated_quoted_table_name():

    schema_text = """
    table name "EmployeeData
    column names employee_id, salary
    """

    with pytest.raises(SchemaValidationError):
        parse_multi_table_schema(schema_text)

def test_parse_multi_table_schema_accepts_quoted_table_name_with_spaces():

    schema_text = """
    table name "Employee Data"
    column names employee_id, salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            '"Employee Data"': [
                "employee_id",
                "salary"
            ]
        }
    }
def test_parse_multi_table_schema_rejects_duplicate_table_name():

    schema_text = """
    table name employee_tbl
    column names employee_id
    
    table name EMPLOYEE_TBL
    column names salary
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(schema_text)
        
    assert exc_info.value.code == "SCHEMA_DUPLICATE_TABLE"

def test_parse_multi_table_schema_accepts_quoted_table_names_with_different_case():

    schema_text = """
    table name "EmployeeData"
    column names employee_id

    table name "employeedata"
    column names salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            '"EmployeeData"': ["employee_id"],
            '"employeedata"': ["salary"],
        }
    }
def test_parse_multi_table_schema_rejects_duplicate_unquoted_and_quoted_table_names():

    schema_text = """
    table name employee_tbl
    column names employee_id

    table name "employee_tbl"
    column names salary
    """

    with pytest.raises(SchemaValidationError):
        parse_multi_table_schema(schema_text)

def test_parse_multi_table_schema_accepts_table_names_with_different_case():

    schema_text = """
    table name "Employee_tbl"
    column names employee_id

    table name employee_tbl
    column names salary
    """

    result = parse_multi_table_schema(schema_text)

    assert result == {
        "tables": {
            '"Employee_tbl"': ["employee_id"],
            "employee_tbl": ["salary"],
        }
    }
def test_parser_rejects_duplicate_unquoted_and_quoted_column_names():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "employee_id"
    """

    with pytest.raises(SchemaValidationError) as exc_info:
        parse_multi_table_schema(raw_schema)

    assert exc_info.value.code == "SCHEMA_DUPLICATE_COLUMN"
def test_parser_treats_quoted_and_unquoted_columns_with_different_case_as_distinct():

    raw_schema = """
    table name employee_tbl
    column names employee_id, "Employee_ID"
    """

    schema = parse_multi_table_schema(raw_schema)

    assert schema["tables"]["employee_tbl"] == [
        "employee_id",
        '"Employee_ID"',
    ]
def test_build_database_schema_registry_preserves_all_tables():

    schema = {
        "tables": {
            "product_tbl": ["prdno", "qty"],
            "prdtab": ["prdno", "prdname"],
            "factory_tbl": ["factno", "factname"],
        }
    }

    result = build_database_schema_registry(schema)

    assert list(result["tables"].keys()) == [
        "product_tbl",
        "prdtab",
        "factory_tbl",
    ]


def test_build_database_schema_registry_preserves_column_metadata():

    schema = {
        "tables": {
            "product_tbl": ["prdno", "qty"],
        },
        "column_metadata": {
            "product_tbl": {
                "qty": {
                    "data_type": "DECIMAL",
                    "precision": 11,
                    "scale": 3,
                    "nullable": False,
                }
            }
        },
        "indexes": {},
    }

    result = build_database_schema_registry(schema)

    assert result["tables"]["product_tbl"]["columns"]["qty"] == {
        "column_name": "qty",
        "table_name": "product_tbl",
        "metadata": {
            "data_type": "DECIMAL",
            "precision": 11,
            "scale": 3,
            "nullable": False,
        },
    }


def test_build_database_schema_registry_preserves_indexes():

    schema = {
        "tables": {
            "product_tbl": [
                "stkcod",
                "strndat",
                "strnno",
                "trn_type",
            ]
        },
        "indexes": {
            "product_tbl": [
                {
                    "name": "strn_stk_idx",
                    "unique": True,
                    "columns": [
                        "stkcod",
                        "strndat",
                        "strnno",
                        "trn_type",
                    ],
                }
            ]
        },
    }

    result = build_database_schema_registry(schema)

    assert result["tables"]["product_tbl"]["indexes"] == [
        {
            "name": "strn_stk_idx",
            "unique": True,
            "columns": [
                "stkcod",
                "strndat",
                "strnno",
                "trn_type",
            ],
        }
    ]


def test_build_database_schema_registry_preserves_duplicate_columns():

    schema = {
        "tables": {
            "product_tbl": ["prdno", "qty"],
            "prdtab": ["prdno", "prdname"],
        }
    }

    result = build_database_schema_registry(schema)

    product_column = (
        result["tables"]["product_tbl"]["columns"]["prdno"]
    )

    description_column = (
        result["tables"]["prdtab"]["columns"]["prdno"]
    )

    assert product_column["table_name"] == "product_tbl"
    assert description_column["table_name"] == "prdtab"


def test_build_database_schema_registry_keeps_legacy_schema_compatible():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "salary",
            ]
        }
    }

    result = build_database_schema_registry(schema)

    assert result["tables"]["employee_tbl"]["columns"]["salary"] == {
        "column_name": "salary",
        "table_name": "employee_tbl",
        "metadata": {},
    }

    assert result["tables"]["employee_tbl"]["indexes"] == []


def test_build_database_schema_registry_uses_independent_metadata():

    schema = {
        "tables": {
            "product_tbl": ["qty"],
        },
        "column_metadata": {
            "product_tbl": {
                "qty": {
                    "data_type": "DECIMAL",
                    "details": {
                        "precision": 11,
                    },
                }
            }
        },
        "indexes": {
            "product_tbl": [
                {
                    "name": "qty_idx",
                    "unique": False,
                    "columns": ["qty"],
                }
            ]
        },
    }

    result = build_database_schema_registry(schema)

    result["tables"]["product_tbl"]["columns"]["qty"][
        "metadata"
    ]["details"]["precision"] = 5

    result["tables"]["product_tbl"]["indexes"][0][
        "columns"
    ].append("another_column")

    assert (
        schema["column_metadata"]["product_tbl"]["qty"]
        ["details"]["precision"]
        == 11
    )

    assert schema["indexes"]["product_tbl"][0]["columns"] == [
        "qty"
    ]

def test_extract_date_columns_from_registry_uses_data_types():

    registry = {
        "tables": {
            "product_tbl": {
                "columns": {
                    "event_dt": {
                        "metadata": {
                            "data_type": "DATE"
                        }
                    },
                    "created_at": {
                        "metadata": {
                            "data_type": "DATETIME"
                        }
                    },
                    "prod_date": {
                        "metadata": {
                            "data_type": "CHAR"
                        }
                    },
                    "qty": {
                        "metadata": {
                            "data_type": "DECIMAL"
                        }
                    },
                }
            }
        }
    }

    result = extract_date_columns_from_registry(
        registry,
        ["product_tbl"]
    )

    assert result == [
        "event_dt",
        "created_at",
    ]


def test_extract_date_columns_from_registry_ignores_unrequired_tables():

    registry = {
        "tables": {
            "product_tbl": {
                "columns": {
                    "qty": {
                        "metadata": {
                            "data_type": "DECIMAL"
                        }
                    }
                }
            },
            "history_tbl": {
                "columns": {
                    "created_at": {
                        "metadata": {
                            "data_type": "DATE"
                        }
                    }
                }
            }
        }
    }

    result = extract_date_columns_from_registry(
        registry,
        ["product_tbl"]
    )

    assert result == []


def test_extract_date_columns_from_registry_supports_legacy_fallback():

    registry = {
        "tables": {
            "product_tbl": {
                "columns": {
                    "prod_date": {
                        "metadata": {}
                    },
                    "created_at": {
                        "metadata": {}
                    },
                    "qty": {
                        "metadata": {}
                    }
                }
            }
        }
    }

    result = extract_date_columns_from_registry(
        registry,
        ["product_tbl"]
    )

    assert result == [
        "prod_date",
        "created_at",
    ]