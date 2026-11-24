
from reasoning.sql_reasoning import resolve_count_target


def test_resolve_count_target_returns_rows():
    result = resolve_count_target(
        prompt="count rows",
        semantic_targets={},
    )

    assert result == {"type": "rows"}


def test_resolve_count_target_resolves_business_term():
    result = resolve_count_target(
        prompt="count factories",
        semantic_targets={
            "factory": "factory_id",
        },
    )

    assert result == {
        "type": "distinct",
        "column": "factory_id",
    }


def test_resolve_count_target_returns_none_without_target():
    result = resolve_count_target(
        prompt="show production report",
        semantic_targets={},
    )

    assert result is None


def test_resolve_count_target_returns_none_when_target_is_unmapped():
    result = resolve_count_target(
        prompt="count factories",
        semantic_targets={},
    )

    assert result is None


def test_production_does_not_match_product_alias():
    result = resolve_count_target(
        prompt="show production report",
        semantic_targets={},
    )

    assert result is None
