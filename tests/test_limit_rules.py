import pytest

from reasoning.sql_reasoning import resolve_limit_strategy


@pytest.mark.parametrize(
    ("prompt", "expected"),
    [
        (
            "first 5 production transactions",
            {"type": "first_n", "limit": 5},
        ),
        (
            "أول 5 معاملات إنتاج",
            {"type": "first_n", "limit": 5},
        ),
        (
            "اول 5 معاملات إنتاج",
            {"type": "first_n", "limit": 5},
        ),
        (
            "latest 10 production transactions",
            {"type": "latest_n", "limit": 10},
        ),
        (
            "آخر 10 معاملات إنتاج",
            {"type": "latest_n", "limit": 10},
        ),
        (
            "أحدث 10 معاملات إنتاج",
            {"type": "latest_n", "limit": 10},
        ),
        (
            "top 3 factories",
            {"type": "top_n", "limit": 3},
        ),
        (
            "أفضل 3 مصانع",
            {"type": "top_n", "limit": 3},
        ),
        (
            "bottom 4 factories",
            {"type": "bottom_n", "limit": 4},
        ),
        (
            "أقل 4 مصانع",
            {"type": "bottom_n", "limit": 4},
        ),
    ],
)
def test_resolve_limit_strategy_languages(prompt, expected):
    assert resolve_limit_strategy(prompt) == expected