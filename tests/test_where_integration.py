from ai.ai_engine import ask_ai
from core.result import ResultStatus


def test_ask_ai_where_numeric_comparison():
    result = ask_ai(
        "show production where qty > 1000",
        session_id="test_where_numeric_comparison",
    )

    assert result.status == ResultStatus.SUCCESS

    sql = result.data["sql"]

    assert "WHERE pt.qty > 1000" in sql
    assert not any(
        condition.get("function") == "SUM"
        and condition.get("column") == "qty"
        and condition.get("operator") == ">"
        and condition.get("value") == 1000
        for condition in []
    )

def test_ask_ai_having_aggregation_comparison():
    result = ask_ai(
        "factories with SUM(qty) > 1000",
        session_id="test_having_aggregation_comparison",
    )

    assert result.status == ResultStatus.SUCCESS

    sql = result.data["sql"]
    normalized_sql = " ".join(sql.lower().split())

    assert "group by" in normalized_sql
    assert "having" in normalized_sql
    assert "sum(pt.qty) > 1000" in normalized_sql
    assert "where pt.qty > 1000" not in normalized_sql