
import pytest
import ai.ai_engine as ai_engine
import schema.schema_utils as schema_utils
from ai.ai_engine import (
    select_demo_schema,
    get_active_schema,
    save_user_schema,
    get_active_schema,
    )
from core.config import DEMO_SCHEMAS
from core.result import ResultStatus
from core.column_aliases import get_column_aliases
from reasoning.sql_reasoning import (
    build_query_plan,
    parse_multi_table_schema,
)
from compiler.query_ast import build_ast
from compiler.ast_compiler import compile_sql_ast

@pytest.mark.parametrize(
    ("prompt", "expected_schema"),
    [
        ("sales revenue report", "sales_demo"),
        ("production report", "production_demo"),
        ("salary report", "hr_demo"),
        ("employee salary report", "hr_demo"),
        ("تقرير الرواتب", "hr_demo"),
    ],
)
def test_select_demo_schema_by_domain(
    prompt,
    expected_schema,
    monkeypatch
):
    monkeypatch.setattr(
        ai_engine,
        "ENABLE_DEMO_SCHEMA_FALLBACK",
        True
    )

    assert select_demo_schema(prompt) == expected_schema

def test_selected_demo_schema_exists():
    for schema_name in (
        "sales_demo",
        "production_demo",
        "hr_demo",
    ):
        assert schema_name in DEMO_SCHEMAS
        assert DEMO_SCHEMAS[schema_name]["schema"].strip()

def test_user_schema_takes_priority_over_demo_schema():
    user_schema = """
table client_employees
columns
emp_no
emp_name
monthly_salary
"""

    session = {
        "user_schema": user_schema,
    }

    active_schema = get_active_schema(
        session,
        "salary report",
    )

    assert active_schema == user_schema

def test_generic_prompt_uses_default_demo_schema_when_fallback_enabled(
    monkeypatch,
):
    monkeypatch.setattr(
        ai_engine,
        "ENABLE_DEMO_SCHEMA_FALLBACK",
        True,
    )
    monkeypatch.setattr(
        ai_engine,
        "DEFAULT_DEMO_SCHEMA",
        "sales_demo",
    )

    assert ai_engine.select_demo_schema("show records") == "sales_demo"

def test_generic_prompt_returns_none_when_fallback_disabled(
    monkeypatch,
):
    monkeypatch.setattr(
        ai_engine,
        "ENABLE_DEMO_SCHEMA_FALLBACK",
        False,
    )

    assert ai_engine.select_demo_schema("show records") is None

def test_hr_column_aliases_are_loaded_from_central_library():
    aliases = get_column_aliases(
        domain_name="hr",
        columns=[
            "employee_id",
            "employee_name",
            "department_id",
            "department_name",
            "salary",
            "hire_date",
            "employment_status",
        ],
    )

    assert "رقم الموظف" in aliases["employee_id"]
    assert "اسم الموظف" in aliases["employee_name"]
    assert "اسم القسم" in aliases["department_name"]
    assert "الراتب" in aliases["salary"]
    assert "تاريخ التعيين" in aliases["hire_date"]

    assert set(aliases) == {
        "employee_id",
        "employee_name",
        "department_id",
        "department_name",
        "salary",
        "hire_date",
        "employment_status",
    }

def test_hr_alias_comparison_works_through_query_plan():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["hr_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "الراتب أكبر من 10000",
        schema,
    )

    assert {
        "type": "comparison",
        "column": "salary",
        "operator": ">",
        "value": 10000,
    } in query_plan["conditions"]

def test_sales_alias_comparison_works_through_query_plan():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["sales_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "sales قيمة المبيعات أكبر من 10000",
        schema,
    )

    assert {
        "type": "comparison",
        "column": "sales_amount",
        "operator": ">",
        "value": 10000,
    } in query_plan["conditions"]

def test_production_alias_comparison_works_through_query_plan():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["production_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "production الكمية أكبر من 1000",
        schema,
    )

    assert {
        "type": "comparison",
        "column": "qty",
        "operator": ">",
        "value": 1000,
    } in query_plan["conditions"]

def test_sales_query_plan_uses_measure_from_active_schema():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["sales_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "sales report",
        schema,
    )

    assert "sales_amount" in query_plan["measures"]
    assert "sales_amt" not in query_plan["measures"]

def test_production_query_plan_uses_measure_from_active_schema():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["production_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "production report",
        schema,
    )

    assert "qty" in query_plan["measures"]

def test_hr_query_plan_uses_measure_from_active_schema():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["hr_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "salary report",
        schema,
    )

    assert "salary" in query_plan["measures"]

def compile_demo_sql(prompt, demo_name):
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS[demo_name]["schema"]
    )

    query_plan = build_query_plan(prompt, schema)

    ast = build_ast(query_plan)

    sql = compile_sql_ast(
        ast,
        query_plan["schema"],
        query_plan["alias_map"],
    )

    return query_plan, ast, sql

def test_sales_demo_sql_uses_actual_sales_column():
    query_plan, ast, sql = compile_demo_sql(
        "sales report",
        "sales_demo",
    )

    assert "sales_amount" in query_plan["measures"]
    assert "sales_amount" in sql
    assert "sales_amt" not in sql

def test_production_demo_sql_uses_actual_quantity_column():
    query_plan, ast, sql = compile_demo_sql(
        "production report",
        "production_demo",
    )

    assert "qty" in query_plan["measures"]
    assert "qty" in sql

def test_hr_demo_sql_uses_actual_salary_column():
    query_plan, ast, sql = compile_demo_sql(
        "salary report",
        "hr_demo",
    )

    assert "salary" in query_plan["measures"]
    assert "salary" in sql
    assert "sales_amt" not in sql

def test_sales_measure_mapping_works_without_generic_keywords(
    monkeypatch,
):
    # Ensure the result comes from domain-specific mapping.
    monkeypatch.setattr(
        schema_utils,
        "MEASURE_KEYWORDS",
        [],
    )

    query_plan, ast, sql = compile_demo_sql(
        "sales report",
        "sales_demo",
    )

    assert "sales_amount" in query_plan["measures"]
    assert "sales_amt" not in query_plan["measures"]

    normalized_sql = sql.lower()

    assert "sales_amount" in normalized_sql
    assert "sales_amt" not in normalized_sql

def test_hr_measure_mapping_uses_custom_schema_column():
    schema = parse_multi_table_schema("""
table employee_tbl
columns
employee_id
employee_name
department_id
monthly_comp
hire_date
employment_status

table department_tbl
columns
department_id
department_name
""")

    query_plan = build_query_plan(
        "salary report",
        schema,
    )

    # The actual schema column must be selected.
    assert "monthly_comp" in query_plan["measures"]
    assert "salary" not in query_plan["measures"]

    ast = build_ast(query_plan)

    # The AST must aggregate the actual schema column.
    assert any(
        node.get("type") == "aggregation"
        and node.get("column") == "monthly_comp"
        for node in ast["select"]
    )

    sql = compile_sql_ast(
        ast,
        query_plan["schema"],
        query_plan["alias_map"],
    )

    assert "monthly_comp" in sql.lower()

def test_hr_unmatched_measure_is_not_invented():
    schema = parse_multi_table_schema("""
table employee_tbl
columns
employee_id
employee_name
department_id
monthly_compensation
hire_date
employment_status

table department_tbl
columns
department_id
department_name
""")

    query_plan = build_query_plan(
        "salary report",
        schema,
    )

    # The supplied schema really contains this column.
    assert (
        "monthly_compensation"
        in schema["tables"]["employee_tbl"]
    )

    # No configured salary column candidate matches it.
    assert "salary" not in query_plan["measures"]
    assert "monthly_compensation" not in query_plan["measures"]
    assert query_plan["measures"] == []

def test_unmapped_hr_measure_stops_before_ast(monkeypatch):
    session_id = "test_unmapped_hr_measure"

    schema_text = """
table employee_tbl
columns
employee_id
employee_name
department_id
monthly_compensation
hire_date
employment_status

table department_tbl
columns
department_id
department_name
"""

    # Isolate this test from other sessions.
    ai_engine.sessions.pop(session_id, None)

    session = ai_engine.get_session(session_id)
    session["user_schema"] = schema_text

    def fail_if_called(*args, **kwargs):
        pytest.fail(
            "AST/SQL processing must not continue "
            "when the required measure is unmapped"
        )

    monkeypatch.setattr(
        ai_engine,
        "build_ast",
        fail_if_called,
    )

    monkeypatch.setattr(
        ai_engine,
        "compile_sql_ast",
        fail_if_called,
    )

    try:
        result = ai_engine.ask_ai(
            "salary report",
            session_id,
        )

        assert result.code == "MEASURE_NOT_MAPPED"
        assert result.stage == "query_plan_validation"
        assert result.message
        assert "schema" in result.message.lower()


    finally:
        ai_engine.sessions.pop(session_id, None)

def test_get_session_creates_new_session():
    session_id = "test_new_session"

    ai_engine.sessions.pop(session_id, None)

    try:
        session = ai_engine.get_session(session_id)

        assert session == {
            "history": [],
            "user_schema": None,
        }

        assert session_id in ai_engine.sessions

    finally:
        ai_engine.sessions.pop(session_id, None)

def test_get_session_returns_existing_session():
    session_id = "test_existing_session"

    ai_engine.sessions.pop(session_id, None)

    try:
        first_session = ai_engine.get_session(session_id)
        first_session["history"].append({
            "role": "user",
            "content": "test",
        })

        second_session = ai_engine.get_session(session_id)

        assert second_session is first_session
        assert len(second_session["history"]) == 1

    finally:
        ai_engine.sessions.pop(session_id, None)

@pytest.mark.parametrize(
    "prompt",
    [
        "table name prod_tbl",
        "show columns for employees",
        "column names: id, name",
        "employee fields",
        "TABLE NAME prod_tbl",
    ],
)
def test_extract_schema_from_prompt_detects_schema(prompt):
    assert ai_engine.extract_schema_from_prompt(prompt) == prompt

@pytest.mark.parametrize(
    "prompt",
    [
        "show production report",
        "total sales today",
        "salary by department",
        "",
    ],
)
def test_extract_schema_from_prompt_returns_none(prompt):
    assert ai_engine.extract_schema_from_prompt(prompt) is None

def test_save_user_schema_saves_schema_and_clears_history():
    session = {
        "history": [
            {"role": "user", "content": "old question"},
            {"role": "assistant", "content": "old answer"},
        ],
        "user_schema": None,
    }

    prompt = """
table name prod_tbl
columns
factory_id
prod_id
qty
"""

    result = ai_engine.save_user_schema(session, prompt)

    assert result is True
    assert session["user_schema"] == prompt
    assert session["history"] == []

def test_save_user_schema_returns_false_without_changing_session():
    session = {
        "history": [
            {"role": "user", "content": "old question"},
        ],
        "user_schema": None,
    }

    prompt = "total production by factory"

    original_history = session["history"].copy()

    result = ai_engine.save_user_schema(session, prompt)

    assert result is False
    assert session["user_schema"] is None
    assert session["history"] == original_history

def test_get_active_schema_returns_none_when_no_schema_available(
    monkeypatch,
):
    session = {
        "user_schema": None,
    }

    monkeypatch.setattr(
        ai_engine,
        "select_demo_schema",
        lambda prompt: None,
    )

    assert ai_engine.get_active_schema(
        session,
        "show records",
    ) is None

def test_get_active_schema_uses_demo_schema_when_user_schema_missing(monkeypatch):
    expected_schema = "table name sales_tbl\ncolumn names id, amount"

    monkeypatch.setattr(
        ai_engine,
        "select_demo_schema",
        lambda prompt: "test_demo"
    )

    monkeypatch.setattr(
        ai_engine,
        "DEMO_SCHEMAS",
        {
            "test_demo": {
                "schema": expected_schema
            }
        }
    )

    session = {"user_schema": None}

    result = ai_engine.get_active_schema(session, "sales report")

    assert result == expected_schema

def test_ask_ai_returns_schema_required_without_active_schema(monkeypatch):
    session_id = "test_missing_schema"

    ai_engine.sessions.pop(session_id, None)

    def fail_if_called(*args, **kwargs):
        pytest.fail("create_query_plan should not be called without schema")

    monkeypatch.setattr(
        ai_engine,
        "create_query_plan",
        fail_if_called
    )

    try:
        result = ai_engine.ask_ai(
            prompt="show me a report",
            session_id=session_id
        )

        assert result.status == ResultStatus.NEEDS_INPUT
        assert result.code == "SCHEMA_REQUIRED"
        assert result.stage == "schema_check"

    finally:
        ai_engine.sessions.pop(session_id, None)

def test_production_demo_schema_contains_factory_name():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["production_demo"]["schema"]
    )

    assert "factory_name" in schema["tables"]["factory_tbl"]

def test_production_query_plan_resolves_factory_display_column():
    schema = parse_multi_table_schema(
        DEMO_SCHEMAS["production_demo"]["schema"]
    )

    query_plan = build_query_plan(
        "production report order by factory name",
        schema,
    )

    assert query_plan["order_strategy"] == {
        "type": "column",
        "column": "factory_name",
        "direction": "ASC",
    }

def test_user_schema_without_factory_name_does_not_use_display_column():
    user_schema = """
    table prod_tbl
    columns
    factory_id
    prod_id
    prod_date
    qty
    """

    schema = parse_multi_table_schema(user_schema)

    query_plan = build_query_plan(
        "production report order by factory name",
        schema,
    )

    assert query_plan["order_strategy"] is None

def test_user_schema_without_factory_id_does_not_use_semantic_column():

    user_schema = """
    table prod_tbl
    columns
    prod_id
    prod_date
    qty
    """

    schema = parse_multi_table_schema(user_schema)

    query_plan = build_query_plan(
        "production report order by factory",
        schema,
    )

    assert query_plan["order_strategy"] is None

def test_production_query_plan_orders_by_factory_semantic_column():

    query_plan, _, _ = compile_demo_sql(
        "production report order by factory",
        "production_demo"
    )

    assert query_plan["order_strategy"] == {
        "type": "column",
        "column": "factory_id",
        "direction": "ASC"
    }

def test_production_query_plan_orders_by_factory_descending():

    query_plan, _, _ = compile_demo_sql(
        "production report order by factory descending",
        "production_demo"
    )

    assert query_plan["order_strategy"] == {
        "type": "column",
        "column": "factory_id",
        "direction": "DESC"
    }

def test_query_plan_preserves_column_registry(monkeypatch):
    schema = parse_multi_table_schema("""
table employee_tbl
columns
employee_id
department_id
salary

table department_tbl
columns
department_id
department_name
""")

    monkeypatch.setattr(
        "reasoning.sql_reasoning.resolve_required_tables",
        lambda prompt, schema: [
            "employee_tbl",
            "department_tbl",
        ],
    )

    query_plan = build_query_plan(
        "salary report",
        schema,
    )

    registry = query_plan["column_registry"]

    assert "employee_tbl" in registry
    assert "department_tbl" in registry

def test_informix_decimal_measure_allows_sum(monkeypatch):
    session_id = "test_informix_decimal_measure"

    schema_text = """
TABLE prod_tbl
(
    factory_id CHAR(2),
    prod_id CHAR(33),
    prod_date DATE,
    qty DECIMAL(11,3)
)

TABLE prod_desc
(
    prod_id CHAR(33),
    prod_name CHAR(130)
)

TABLE factory_tbl
(
    factory_id CHAR(2),
    factory_name CHAR(130)
)
"""

    ai_engine.sessions.pop(session_id, None)

    session = ai_engine.get_session(session_id)
    session["user_schema"] = schema_text

    try:
        result = ai_engine.ask_ai(
            "total production",
            session_id,
        )

        assert result.status == ResultStatus.SUCCESS
        assert result.code == "SQL_COMPILED"
        assert result.data["sql"]

    finally:
        ai_engine.sessions.pop(session_id, None)

def test_informix_char_measure_rejects_sum(monkeypatch):
    session_id = "test_informix_char_measure"

    schema_text = """
TABLE prod_tbl
(
    factory_id CHAR(2),
    prod_id CHAR(33),
    prod_date DATE,
    qty CHAR(10)
)

TABLE prod_desc
(
    prod_id CHAR(33),
    prod_name CHAR(130)
)

TABLE factory_tbl
(
    factory_id CHAR(2),
    factory_name CHAR(130)
)
"""

    ai_engine.sessions.pop(session_id, None)

    session = ai_engine.get_session(session_id)
    session["user_schema"] = schema_text

    def fail_if_called(*args, **kwargs):
        pytest.fail(
            "AST/SQL processing must not continue "
            "when SUM is incompatible with CHAR"
        )

    monkeypatch.setattr(ai_engine, "build_ast", fail_if_called)
    monkeypatch.setattr(ai_engine, "compile_sql_ast", fail_if_called)

    try:
        result = ai_engine.ask_ai(
            "total production",
            session_id,
        )

        assert result.status == ResultStatus.FAILURE
        assert result.stage == "query_plan_validation"
        assert result.code == "MEASURE_AGGREGATION_INCOMPATIBLE"
        assert result.message

    finally:
        ai_engine.sessions.pop(session_id, None)

def test_legacy_schema_without_type_metadata_allows_sum():
    session_id = "test_legacy_schema_without_metadata"

    schema_text = """
table prod_tbl
columns
factory_id
prod_id
prod_date
qty

table prod_desc
columns
prod_id
prod_name

table factory_tbl
columns
factory_id
factory_name
"""

    ai_engine.sessions.pop(session_id, None)

    session = ai_engine.get_session(session_id)
    session["user_schema"] = schema_text

    try:
        result = ai_engine.ask_ai(
            "total production",
            session_id,
        )

        assert result.status == ResultStatus.SUCCESS
        assert result.code == "SQL_COMPILED"
        assert result.data["sql"]

    finally:
        ai_engine.sessions.pop(session_id, None)
