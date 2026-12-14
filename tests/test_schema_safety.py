import pytest

from reasoning.sql_reasoning import (
    SchemaValidationError,
    get_default_table,
    prepare_query_context,
    resolve_required_tables,
    detect_tables_from_columns,
)
from schema.schema_utils import (
    build_semantic_targets,
    build_display_targets,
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

    assert exc_info.value.code == "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS"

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

    assert exc_info.value.code == "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS"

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
def test_resolve_required_tables_uses_default_table_fallback(
    monkeypatch
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
            "department_tbl": ["department_id", "department_name"],
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.detect_tables_from_columns",
        lambda prompt, schema: []
    )

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_tables_from_entities",
        lambda prompt, schema: []
    )

    result = resolve_required_tables(
        "اعرض تقريرًا عامًا",
        schema
    )

    assert result == ["employee_tbl"]
def test_resolve_required_tables_ignores_unknown_detector_table(
    monkeypatch
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.detect_tables_from_columns",
        lambda prompt, schema: ["unknown_tbl"]
    )

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_tables_from_entities",
        lambda prompt, schema: []
    )

    result = resolve_required_tables(
        "اعرض إجمالي الرواتب",
        schema
    )

    assert result == ["employee_tbl"]
def test_resolve_required_tables_filters_unknown_tables(
    monkeypatch
):

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
            "department_tbl": ["department_id"],
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.detect_tables_from_columns",
        lambda prompt, schema: [
            "unknown_tbl",
            "employee_tbl",
            "department_tbl",
        ]
    )

    result = resolve_required_tables(
        "اعرض إجمالي الرواتب",
        schema
    )

    assert result == [
        "department_tbl",
        "employee_tbl",
    ]
def test_prepare_query_context_allows_empty_unrequired_table(
    monkeypatch
):

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "salary",
                "department_id",
            ],
            "department_tbl": [],
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_required_tables",
        lambda prompt, schema: ["employee_tbl"]
    )

    result = prepare_query_context(
        "اعرض إجمالي الرواتب",
        schema,
        {}
    )

    assert result["required_tables"] == ["employee_tbl"]

def test_prepare_query_context_rejects_required_table_without_columns(
    monkeypatch
):

    schema = {
        "tables": {
            "employee_tbl": []
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_required_tables",
        lambda prompt, schema: ["employee_tbl"]
    )

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب",
            schema,
            {}
        )

    assert (
        exc_info.value.code
        == "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS"
    )
@pytest.mark.parametrize(
    "columns",
    [
        "employee_id, salary",
        None,
        {},
        123,
    ]
)
def test_prepare_query_context_rejects_invalid_required_table_columns(
    monkeypatch,
    columns
):

    schema = {
        "tables": {
            "employee_tbl": columns
        }
    }

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_required_tables",
        lambda prompt, schema: ["employee_tbl"]
    )

    with pytest.raises(SchemaValidationError) as exc_info:
        prepare_query_context(
            "اعرض إجمالي الرواتب",
            schema,
            {}
        )

    assert (
        exc_info.value.code
        == "QUERY_REQUIRED_TABLE_WITHOUT_COLUMNS"
    )
def test_detect_tables_from_columns_detects_matching_column():

    schema = {
        "tables": {
            "employee_tbl": ["employee_id", "salary"],
            "department_tbl": ["department_id", "department_name"],
        }
    }

    result = detect_tables_from_columns(
        "اعرض salary",
        schema
    )

    assert result == {"employee_tbl"}
def test_detect_tables_from_columns_avoids_partial_column_match():

    schema = {
        "tables": {
            "table_a": ["id"],
            "table_b": ["department_id"],
        }
    }

    result = detect_tables_from_columns(
        "اعرض department_id",
        schema
    )

    assert result == {"table_b"}
def test_detect_tables_from_columns_matches_quoted_column_name():

    schema = {
        "tables": {
            "employee_tbl": [
                '"Employee Name"',
                "employee_id",
            ]
        }
    }

    result = detect_tables_from_columns(
        "اعرض Employee Name",
        schema
    )

    assert result == {"employee_tbl"}
def test_detect_tables_from_columns_matches_quoted_column_with_comma():

    schema = {
        "tables": {
            "orders_tbl": [
                '"Order, Number"',
                "order_date",
            ]
        }
    }

    result = detect_tables_from_columns(
        "اعرض Order, Number",
        schema
    )

    assert result == {"orders_tbl"}
from reasoning.sql_reasoning import resolve_tables_from_entities


def test_resolve_tables_from_entities_detects_factory():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "prod_date",
                "qty"
            ],
            "employee_tbl": [
                "employee_id",
                "employee_name"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "show factories",
        schema
    )

    assert result == {"prod_tbl"}
def test_resolve_tables_from_entities_detects_multiple_entities():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "qty"
            ],
            "prod_desc": [
                "prod_id",
                "prod_name"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "show factories and products",
        schema
    )

    assert result == {"prod_tbl", "prod_desc"}
def test_resolve_tables_from_entities_ignores_missing_tables():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "qty"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "show factories and products",
        schema
    )

    assert result == {"prod_tbl"}
def test_resolve_tables_from_entities_returns_empty_when_no_entity_matches():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "qty"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "show total quantity",
        schema
    )

    assert result == set()
def test_resolve_tables_from_entities_avoids_partial_word_match():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "qty"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "show factorymanager",
        schema
    )

    assert result == set()
def test_resolve_tables_from_entities_detects_arabic_entity():

    schema = {
        "tables": {
            "prod_tbl": [
                "factory_id",
                "prod_id",
                "qty"
            ]
        }
    }

    result = resolve_tables_from_entities(
        "اعرض المصانع",
        schema
    )

    assert result == {"prod_tbl"}

def test_build_semantic_targets_returns_empty_for_generic_domain():
    assert build_semantic_targets({}) == {}


def test_build_display_targets_returns_empty_for_generic_domain():
    assert build_display_targets({}) == {}


def test_build_semantic_targets_returns_copy():
    config = {
        "semantic_entities": {
            "employee": "employee_id"
        }
    }

    result = build_semantic_targets(config)

    assert result == {"employee": "employee_id"}
    assert result is not config["semantic_entities"]


def test_build_display_targets_returns_copy():
    config = {
        "display_entities": {
            "employee": "employee_name"
        }
    }

    result = build_display_targets(config)

    assert result == {"employee": "employee_name"}
    assert result is not config["display_entities"]

def test_build_semantic_targets_handles_none_value():
    assert build_semantic_targets({
        "semantic_entities": None
    }) == {}

def test_build_display_targets_handles_none_value():
    assert build_display_targets({
        "display_entities": None
    }) == {}

def test_build_semantic_targets_rejects_list_value():
    assert build_semantic_targets({
        "semantic_entities": ["employee_id"]
    }) == {}

def test_build_display_targets_rejects_list_value():
    assert build_display_targets({
        "display_entities": ["employee_name"]
    }) == {}

def test_prepare_query_context_supports_generic_domain():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "employee_name"
            ]
        }
    }

    result = prepare_query_context(
        prompt="hello",
        schema=schema,
        domain_config={}
    )

    assert result["required_tables"] == ["employee_tbl"]
    assert result["semantic_targets"] == {}
    assert result["display_targets"] == {}
    assert result["join_plan"] is None

def test_prepare_query_context_preserves_domain_targets():

    schema = {
        "tables": {
            "employee_tbl": [
                "employee_id",
                "employee_name"
            ]
        }
    }

    domain_config = {
        "semantic_entities": {
            "employee": "employee_id"
        },
        "display_entities": {
            "employee": "employee_name"
        }
    }

    result = prepare_query_context(
        prompt="show employees",
        schema=schema,
        domain_config=domain_config
    )

    assert result["semantic_targets"] == {
        "employee": "employee_id"
    }

    assert result["display_targets"] == {
        "employee": "employee_name"
    }

def test_prepare_query_context_builds_column_registry(monkeypatch):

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

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_required_tables",
        lambda prompt, schema: [
            "employee_tbl",
            "department_tbl"
        ]
    )

    monkeypatch.setattr(
        "reasoning.sql_reasoning.build_join_plan",
        lambda required_tables, relationships: None
    )

    result = prepare_query_context(
        prompt="hello",
        schema=schema,
        domain_config={}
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