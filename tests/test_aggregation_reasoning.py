from reasoning.sql_reasoning import resolve_aggregation_function

def test_resolve_sum_aggregation():
    assert resolve_aggregation_function(
        "total production"
    ) == "SUM"

def test_resolve_average_aggregation():
    assert resolve_aggregation_function(
        "average production"
    ) == "AVG"

def test_resolve_max_aggregation():
    assert resolve_aggregation_function(
        "maximum production"
    ) == "MAX"

def test_resolve_min_aggregation():
    assert resolve_aggregation_function(
        "minimum production"
    ) == "MIN"

def test_resolve_count_aggregation():
    assert resolve_aggregation_function(
        "count factories"
    ) == "COUNT"

def test_resolve_aggregation_returns_none_when_not_requested():
    assert resolve_aggregation_function(
        "show production by factory"
    ) is None

def test_resolve_aggregation_with_multiple_functions():
    assert resolve_aggregation_function(
        "average production and maximum sales"
    ) is None

def test_arabic_minimum_quantity_does_not_match_count():
    result = resolve_aggregation_function(
        "أقل 4 مصانع حسب أقل كمية إنتاج"
    )

    assert result == "MIN"

def test_resolve_aggregation_does_not_default_to_sum():
    result = resolve_aggregation_function(
        "production by factory"
    )

    assert result is None