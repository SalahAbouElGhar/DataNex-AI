import schema.schema_utils as schema_utils

from schema.schema_utils import (
    extract_measure_columns,
    resolve_measure_column,
)
from reasoning.measure_reasoning import (
    evaluate_measure_candidates,
    resolve_requested_measure,
)

def test_configured_measure_column_is_detected_without_keyword():
    columns = [
        "employee_id",
        "department_id",
        "monthly_comp",
        "hire_date",
    ]

    domain_config = {
        "measures": {
            "salary": "monthly_comp",
        }
    }

    assert extract_measure_columns(
        columns,
        domain_config,
    ) == ["monthly_comp"]


def test_configured_measure_missing_from_schema_is_not_added():
    columns = [
        "employee_id",
        "sales_amount",
    ]

    domain_config = {
        "measures": {
            "salary": "salary",
        }
    }

    result = extract_measure_columns(
        columns,
        domain_config,
    )

    assert result == ["sales_amount"]
    assert "salary" not in result

def test_measure_detection_keeps_keyword_fallback():
    columns = [
        "sales_amount",
        "customer_id",
        "sale_date",
    ]

    assert extract_measure_columns(columns) == [
        "sales_amount",
    ]

def test_sales_measure_alias_resolves_to_actual_schema_column(
    monkeypatch,
):
    # Prove this works without generic keyword detection.
    monkeypatch.setattr(
        schema_utils,
        "MEASURE_KEYWORDS",
        [],
    )

    columns = [
        "sale_no",
        "sales_amount",
    ]

    domain_config = {
        "measures": {
            "sales": "sales_amt",
        }
    }

    result = schema_utils.extract_measure_columns(
        columns,
        domain_config,
        domain_name="sales",
    )

    assert result == ["sales_amount"]
    assert "sales_amt" not in result

def test_resolve_measure_column_uses_active_schema():
    sales_column = resolve_measure_column(
        measure_name="sales",
        columns=["sale_no", "sales_amount"],
        domain_config={
            "measures": {
                "sales": "sales_amt",
            }
        },
        domain_name="sales",
    )

    salary_column = resolve_measure_column(
        measure_name="salary",
        columns=["employee_id", "monthly_comp"],
        domain_config={
            "measures": {
                "salary": "salary",
            }
        },
        domain_name="hr",
    )

    assert sales_column == "sales_amount"
    assert salary_column == "monthly_comp"

def test_resolve_measure_column_returns_none_when_unmatched():
    result = resolve_measure_column(
        measure_name="salary",
        columns=["employee_id", "monthly_compensation"],
        domain_config={
            "measures": {
                "salary": "salary",
            }
        },
        domain_name="hr",
    )

    assert result is None

def test_evaluate_measure_candidates_returns_none_when_no_evidence():
    result = evaluate_measure_candidates(
        normalized_prompt="production report",
        candidates=["production"],
        measure_synonyms={
            "production": ["manufacturing", "output"],
        },
    )

    assert result is None

def test_evaluate_measure_candidates_returns_unique_best_candidate():
    result = evaluate_measure_candidates(
        normalized_prompt="total production",
        candidates=["production", "sales"],
        measure_synonyms={
            "production": ["production", "output"],
            "sales": ["revenue", "sales"],
        },
    )

    assert result == "production"

def test_evaluate_measure_candidates_returns_none_when_scores_are_tied():
    result = evaluate_measure_candidates(
        normalized_prompt="production sales",
        candidates=["production", "sales"],
        measure_synonyms={
            "production": ["production"],
            "sales": ["sales"],
        },
    )

    assert result is None
def test_evaluate_measure_candidates_returns_none_for_empty_prompt():
    result = evaluate_measure_candidates(
        normalized_prompt="",
        candidates=["production"],
        measure_synonyms={
            "production": ["production", "output"],
        },
    )

    assert result is None


def test_evaluate_measure_candidates_returns_none_for_empty_candidates():
    result = evaluate_measure_candidates(
        normalized_prompt="total production",
        candidates=[],
        measure_synonyms={
            "production": ["production", "output"],
        },
    )

    assert result is None
def test_resolve_requested_measure_returns_exact_match():
    result = resolve_requested_measure(
        prompt="production report",
        knowledge_context={
            "measures": {
                "production": "qty",
                "sales": "sales_amt",
            },
            "measure_synonyms": {
                "sales": ["production"],
            },
        },
    )

    assert result == "production"


def test_resolve_requested_measure_returns_synonym_match():
    result = resolve_requested_measure(
        prompt="show revenue",
        knowledge_context={
            "measures": {
                "sales": "sales_amt",
            },
            "measure_synonyms": {
                "sales": ["revenue", "income"],
            },
        },
    )

    assert result == "sales"


def test_resolve_requested_measure_resolves_multiple_candidates():
    result = resolve_requested_measure(
        prompt="production output",
        knowledge_context={
            "measures": {},
            "measure_synonyms": {
                "production": ["production", "output"],
                "sales": ["revenue", "income"],
            },
        },
    )

    assert result == "production"


def test_resolve_requested_measure_returns_none_when_unmatched():
    result = resolve_requested_measure(
        prompt="show inventory",
        knowledge_context={
            "measures": {
                "production": "qty",
            },
            "measure_synonyms": {
                "production": ["production", "output"],
            },
        },
    )

    assert result is None

def test_resolve_requested_measure_returns_none_for_empty_knowledge():
    result = resolve_requested_measure(
        prompt="show production",
        knowledge_context={},
    )

    assert result is None


def test_resolve_requested_measure_handles_missing_synonyms():
    result = resolve_requested_measure(
        prompt="show production",
        knowledge_context={
            "measures": {
                "production": "qty",
            },
        },
    )

    assert result == "production"
def test_extract_measure_columns_matches_configured_column_case_insensitively():
    columns = ["employee_id", "MONTHLY_COMP"]

    domain_config = {
        "measures": {
            "salary": "monthly_comp",
        }
    }

    result = extract_measure_columns(
        columns,
        domain_config,
    )

    assert result == ["MONTHLY_COMP"]


def test_extract_measure_columns_detects_multiple_configured_measures():
    columns = [
        "factory_id",
        "production_qty",
        "sales_amount",
        "hire_date",
    ]

    domain_config = {
        "measures": {
            "production": "production_qty",
            "sales": "sales_amount",
        }
    }

    result = extract_measure_columns(
        columns,
        domain_config,
    )

    assert result == [
        "production_qty",
        "sales_amount",
    ]


def test_extract_measure_columns_returns_empty_list_for_empty_columns():
    result = extract_measure_columns(
        [],
        domain_config={
            "measures": {
                "production": "qty",
            }
        },
    )

    assert result == []
def test_resolve_measure_column_returns_none_for_empty_measure_name():
    result = resolve_measure_column(
        measure_name=None,
        columns=["employee_id", "monthly_comp"],
    )

    assert result is None


def test_resolve_measure_column_returns_none_for_empty_columns():
    result = resolve_measure_column(
        measure_name="salary",
        columns=[],
        domain_config={
            "measures": {
                "salary": "monthly_comp",
            }
        },
    )

    assert result is None


def test_resolve_measure_column_matches_case_insensitively():
    result = resolve_measure_column(
        measure_name="SALARY",
        columns=["EMPLOYEE_ID", "MONTHLY_COMP"],
        domain_config={
            "measures": {
                "SALARY": "monthly_comp",
            }
        },
    )

    assert result == "MONTHLY_COMP"

def test_resolve_measure_column_prefers_configured_column():

    result = resolve_measure_column(
        measure_name="sales",
        columns=[
            "sales_amount",
            "sales_amt",
        ],
        domain_config={
            "measures": {
                "sales": "sales_amt",
            }
        },
        domain_name="sales",
    )

    assert result == "sales_amt"

def test_resolve_measure_column_uses_central_candidates():

    result = resolve_measure_column(
        measure_name="sales",
        columns=[
            "sales_amount",
            "sales_amt",
        ],
        domain_config=None,
        domain_name="sales",
    )

    assert result == "sales_amt"

def test_resolve_measure_column_does_not_use_candidates_from_other_domains():

    result = resolve_measure_column(
        measure_name="sales",
        columns=[
            "qty",
            "quantity",
            "production_qty",
        ],
        domain_config=None,
        domain_name="production",
    )

    assert result is None

def test_resolve_measure_column_handles_missing_measures_config():

    result = resolve_measure_column(
        measure_name="sales",
        columns=["sales_amt"],
        domain_config={},
        domain_name="sales",
    )

    assert result == "sales_amt"