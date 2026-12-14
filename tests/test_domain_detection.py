import pytest

from compiler.query_ast import build_ast

from ai.ai_engine import(
    select_demo_schema,
    create_query_plan,
    ask_ai
    )
from core.config import (
    BUSINESS_TERMS,
    DOMAINS
    )
from reasoning.sql_reasoning import (
    resolve_aggregation_function,
    resolve_grouping_dimensions,
    detect_domain,
    detect_domain_from_keywords,
    build_query_plan,
    parse_multi_table_schema,
    resolve_having_condition
)

from core.result import ResultStatus


@pytest.mark.parametrize(
    ("prompt", "expected_domain"),
    [
        ("total production by factory", "production"),
        ("اعرض إجمالي الإنتاج لكل مصنع", "production"),
    ],
)
def test_detect_domain(prompt, expected_domain):
    assert detect_domain(prompt) == expected_domain

def test_detect_domain_returns_generic_when_no_domain_matches():
    assert detect_domain("hello") == "generic"

def test_detect_domain_from_entities():
    assert detect_domain("show factories") == "production"

def test_select_demo_schema_for_arabic_production_prompt():
    assert (
        select_demo_schema("اعرض إجمالي الإنتاج لكل مصنع")
        == select_demo_schema("total production by factory")
    )

def test_arabic_production_aggregation_and_grouping():
    prompt = "اعرض إجمالي الإنتاج لكل مصنع"
    domain_config = DOMAINS["production"]

    aggregation = resolve_aggregation_function(prompt)

    dimensions = resolve_grouping_dimensions(
        prompt,
        domain_config["semantic_entities"],
        domain_config["display_entities"],
        BUSINESS_TERMS,
    )

    assert aggregation == "SUM"
    assert "factory_id" in dimensions


@pytest.mark.parametrize(
    ("prompt", "expected_aggregation"),
    [
        ("average production by factory", "AVG"),
        ("اعرض متوسط الإنتاج لكل مصنع", "AVG"),
    ],
)
def test_production_average_aggregation(prompt, expected_aggregation):
    assert resolve_aggregation_function(prompt) == expected_aggregation


@pytest.mark.parametrize(
    ("prompt", "expected_aggregation"),
    [
        ("count of products by factory", "COUNT"),
        ("اعرض عدد المنتجات لكل مصنع", "COUNT"),
    ],
)
def test_production_count_aggregation(prompt, expected_aggregation):
    assert resolve_aggregation_function(prompt) == expected_aggregation


def test_arabic_production_query_plan():
    prompt = "اعرض إجمالي الإنتاج لكل مصنع"

    schema, plan = create_query_plan(
        session={},
        prompt=prompt,
    )

    assert schema is not None
    assert plan is not None

    assert plan["intent"] == "report"
    assert plan["aggregation_function"] == "SUM"
    assert plan["group_dimensions"] == ["factory_id"]
    assert "qty" in plan["measures"]
    assert plan["has_aggregation"] is True


@pytest.mark.parametrize(
    "prompt",
    [
        "average production by factory",
        "اعرض متوسط الإنتاج لكل مصنع",
    ],
)
def test_production_average_query_plan(prompt):
    schema, plan = create_query_plan(
        session={},
        prompt=prompt,
    )

    assert schema is not None
    assert plan is not None
    assert plan["aggregation_function"] == "AVG"
    assert "qty" in plan["measures"]
    assert "factory_id" in plan["group_dimensions"]


@pytest.mark.parametrize(
    "prompt",
    [
        "count of products by factory",
        "اعرض عدد المنتجات لكل مصنع",
    ],
)
def test_production_count_query_plan(prompt):
    schema, plan = create_query_plan(
        session={},
        prompt=prompt,
    )

    assert schema is not None
    assert plan is not None
    assert plan["aggregation_function"] == "COUNT"
    assert "factory_id" in plan["group_dimensions"]


def test_arabic_production_generates_sql():
    prompt = "اعرض إجمالي الإنتاج لكل مصنع"

    result = ask_ai(
        prompt=prompt,
        session_id="test_arabic_production",
    )

    assert result.status == ResultStatus.SUCCESS, (
        f"stage={result.stage}, "
        f"code={result.code}, "
        f"message={result.message}"
    )

    sql = result.data["sql"].upper()

    assert "SUM(" in sql
    assert "QTY" in sql
    assert "FACTORY_ID" in sql
    assert "GROUP BY" in sql

@pytest.mark.parametrize(
    "prompt",
    [
        "average production by factory",
        "اعرض متوسط الإنتاج لكل مصنع",
    ],
)
def test_production_average_generates_sql(prompt):
    result = ask_ai(
        prompt=prompt,
        session_id=f"test_avg_{prompt}",
    )

    assert result.status == ResultStatus.SUCCESS, (
        f"stage={result.stage}, "
        f"code={result.code}, "
        f"message={result.message}"
    )

    sql = result.data["sql"].upper()

    assert "AVG(" in sql
    assert "QTY" in sql
    assert "FACTORY_ID" in sql
    assert "GROUP BY" in sql

@pytest.mark.parametrize(
    "prompt",
    [
        "count of products by factory",
        "اعرض عدد المنتجات لكل مصنع",
        "اعرض عدد المنتجات بواسطة كل مصنع",
    ],
)
def test_production_count_generates_sql(prompt):
    result = ask_ai(
        prompt=prompt,
        session_id=f"test_count_{prompt}",
    )

    assert result.status == ResultStatus.SUCCESS, (
        f"stage={result.stage}, "
        f"code={result.code}, "
        f"message={result.message}"
    )

    sql = result.data["sql"].upper()

    assert "COUNT(" in sql
    assert "PROD_ID" in sql
    assert "FACTORY_ID" in sql
    assert "GROUP BY" in sql
    assert "COUNT(DISTINCT PT.PROD_ID)" in sql
    assert "COUNT(DISTINCT PT.FACTORY_ID)" not in sql
    print(f"\nPrompt: {prompt}\nSQL:\n{result.data['sql']}")


@pytest.mark.parametrize(
    "prompt",
    [
        "count of products by factory",
        "اعرض عدد المنتجات لكل مصنع",
        "اعرض عدد المنتجات بواسطة كل مصنع"
    ],
)
def test_production_count_groups_by_factory_only(prompt):
    schema, plan = create_query_plan(
        session={},
        prompt=prompt,
    )

    assert schema is not None
    assert plan["group_dimensions"] == ["factory_id"]

@pytest.mark.parametrize(
    ("prompt", "expected_message"),
    [
        (
            "count production",
            "Please specify what you want to count: rows, products, factories, or another entity.",
        ),
        (
            "اعرض عدد الإنتاج",
            "يرجى تحديد ما تريد عَدَّه: عدد الصفوف، أم عدد المنتجات، أم عدد المصانع، أم عنصر آخر.",
        ),
    ],
)
def test_count_without_target_requests_user_input(
    prompt,
    expected_message,
):
    result = ask_ai(
        prompt=prompt,
        session_id=f"test_count_ambiguous_{prompt}",
    )

    assert result.status == ResultStatus.NEEDS_INPUT
    assert result.code == "COUNT_TARGET_REQUIRED"
    assert result.message == expected_message
    assert result.data is None

def test_count_without_resolvable_target_does_not_fall_back_to_measure():
    schema, plan = create_query_plan(
        session={},
        prompt="count production",
    )

    assert schema is not None
    assert plan["aggregation_function"] == "COUNT"
    assert plan["count_target"] is None

    ast = build_ast(plan)

    print("\nCOUNT target:", plan["count_target"])
    print("SELECT AST:", ast["select"])

@pytest.mark.parametrize(
    "prompt, expected",
    [
        ("maximum production by factory", "MAX"),
        ("اعرض أعلى إنتاج لكل مصنع", "MAX"),
        ("minimum production by factory", "MIN"),
        ("اعرض أقل إنتاج لكل مصنع", "MIN"),
    ],
)
def test_max_min_aggregation_function(prompt, expected):
    aggregation = resolve_aggregation_function(prompt)

    assert aggregation == expected

@pytest.mark.parametrize(
    "prompt, expected",
    [
        ("maximum production by factory", "MAX"),
        ("اعرض أعلى إنتاج لكل مصنع", "MAX"),
        ("minimum production by factory", "MIN"),
        ("اعرض أقل إنتاج لكل مصنع", "MIN"),
    ],
)
def test_production_max_min_query_plan(prompt, expected):
    schema, plan = create_query_plan(
        session={},
        prompt=prompt,
    )

    assert schema is not None
    assert plan is not None
    assert plan["aggregation_function"] == expected
    assert "qty" in plan["measures"]
    assert "factory_id" in plan["group_dimensions"]

@pytest.mark.parametrize(
    "prompt, expected",
    [
        ("maximum production by factory", "MAX("),
        ("اعرض أعلى إنتاج لكل مصنع", "MAX("),
        ("minimum production by factory", "MIN("),
        ("اعرض أقل إنتاج لكل مصنع", "MIN("),
    ],
)
def test_production_max_min_generates_sql(prompt, expected):
    result = ask_ai(
        prompt=prompt,
        session_id=f"test_max_min_{prompt}",
    )

    assert result.status == ResultStatus.SUCCESS, (
        f"stage={result.stage}, "
        f"code={result.code}, "
        f"message={result.message}"
    )

    sql = result.data["sql"].upper()

    assert expected in sql
    assert "QTY" in sql
    assert "FACTORY_ID" in sql
    assert "GROUP BY" in sql

def test_production_max_having_generates_sql():
    result = ask_ai(
        prompt="factories with maximum production > 1000",
        session_id="test_max_having",
    )

    assert result.status == ResultStatus.SUCCESS, (
        f"stage={result.stage}, "
        f"code={result.code}, "
        f"message={result.message}"
    )

    sql = result.data["sql"].upper()

    assert "MAX(" in sql
    assert "HAVING" in sql
    assert "> 1000" in sql
    assert "FACTORY_ID" in sql
    assert "GROUP BY" in sql

@pytest.mark.parametrize(
    "prompt, expected_operator, expected_value",
    [
        ("maximum production greater than 1000", ">", 1000),
        ("maximum production less than 1000", "<", 1000),
        ("maximum production at least 1000", ">=", 1000),
        ("maximum production at most 1000", "<=", 1000),
        ("أعلى إنتاج أكبر من 1000", ">", 1000),
        ("أقل إنتاج أقل من 1000", "<", 1000),
        ("إنتاج على الأقل 1000", ">=", 1000),
        ("إنتاج على الأكثر 1000", "<=", 1000),
        ("maximum production > 1000", ">", 1000),
        ("maximum production >= 1000", ">=", 1000),
    ],
)
def test_resolve_having_condition_comparisons(
    prompt,
    expected_operator,
    expected_value,
):
    result = resolve_having_condition(
        prompt=prompt,
        measures=["qty"],
        aggregation_function="MAX",
    )

    assert result is not None
    assert result["function"] == "MAX"
    assert result["column"] == "qty"
    assert result["operator"] == expected_operator
    assert result["value"] == expected_value

def test_resolve_having_condition_without_comparison():
    result = resolve_having_condition(
        prompt="maximum production by factory",
        measures=["qty"],
        aggregation_function="MAX",
    )

    assert result is None


def test_resolve_having_condition_implicit_sum():
    result = resolve_having_condition(
        prompt="production greater than 1000",
        measures=["qty"],
        aggregation_function=None,
    )

    assert result == {
        "function": "SUM",
        "column": "qty",
        "operator": ">",
        "value": 1000,
    }
def test_detect_domain_returns_generic_when_entity_is_ambiguous():

    assert detect_domain("show products") == "generic"
def test_detect_domain_selects_domain_with_higher_entity_score():

    assert detect_domain("show factories and products") == "production"

def test_detect_domain_from_keywords_avoids_partial_word_match():
    assert detect_domain_from_keywords("xproductionx") is None

def test_detect_domain_from_keywords_matches_complete_keyword():
    assert detect_domain_from_keywords("total production") == "production"

def test_detect_domain_from_keywords_matches_multi_word_keyword():
    assert detect_domain_from_keywords("human resources") == "hr"

def test_detect_domain_from_keywords_matches_arabic_keyword():
    assert detect_domain_from_keywords("إجمالي الإنتاج") == "production"

def test_detect_domain_from_keywords_matches_arabic_multi_word_keyword():
    assert detect_domain_from_keywords("الموارد البشرية") == "hr"

def test_detect_domain_falls_back_to_entities():

    assert detect_domain("show factories") == "production"

def test_detect_domain_prefers_keywords_over_entities():
    assert detect_domain("production factories") == "production"

def test_detect_domain_returns_generic_when_no_detector_matches():
    assert detect_domain("hello there") == "generic"