import schema.schema_utils as schema_utils

from schema.schema_utils import (
    extract_measure_columns,
    resolve_measure_column,
)
from reasoning.measure_reasoning import evaluate_measure_candidates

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