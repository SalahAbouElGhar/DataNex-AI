import pytest

from reasoning.sql_reasoning import resolve_ranking_strategy


@pytest.mark.parametrize(
    "prompt, expected",
    [
        (
            "highest production",
            {"type": "top_n", "limit": 1},
        ),
        (
            "top 5 factories",
            {"type": "top_n", "limit": 5},
        ),
        (
            "أفضل 3 مصانع",
            {"type": "top_n", "limit": 3},
        ),
        (
            "bottom 4 products",
            {"type": "bottom_n", "limit": 4},
        ),
        (
            "أقل 4 مصانع",
            {"type": "bottom_n", "limit": 4},
        ),
        (
            "latest 7 sales",
            {"type": "latest_n", "limit": 7},
        ),
        (
            "أحدث 7 مبيعات",
            {"type": "latest_n", "limit": 7},
        ),
        (
            "first 5 employees",
            {"type": "first_n", "limit": 5},
        ),
        (
            "أول 5 موظفين",
            {"type": "first_n", "limit": 5},
        ),
    ],
)
def test_resolve_ranking_strategy_with_explicit_limit(
    prompt,
    expected,
):
    assert resolve_ranking_strategy(prompt) == expected


def test_resolve_ranking_strategy_returns_none_without_ranking():
    assert resolve_ranking_strategy(
        "production by factory"
    ) is None
def test_resolve_ranking_strategy_uses_default_limit_for_english():
    assert resolve_ranking_strategy("top factories") == {
        "type": "top_n",
        "limit": 10,
    }


def test_resolve_ranking_strategy_does_not_apply_default_limit_for_arabic():
    assert resolve_ranking_strategy("أفضل مصانع") is None