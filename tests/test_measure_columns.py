
from schema.schema_utils import extract_measure_columns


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
