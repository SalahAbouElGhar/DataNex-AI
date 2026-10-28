
import pytest

from reasoning.sql_reasoning import resolve_time_filter


@pytest.mark.parametrize(
    "prompt, expected",
    [
        (
            "production today",
            {"type": "relative_period", "period": "day", "offset": 0},
        ),
        (
            "الإنتاج اليوم",
            {"type": "relative_period", "period": "day", "offset": 0},
        ),
        (
            "الإنتاج النهارده",
            {"type": "relative_period", "period": "day", "offset": 0},
        ),
        (
            "production yesterday",
            {"type": "relative_period", "period": "day", "offset": -1},
        ),
        (
            "الإنتاج امبارح",
            {"type": "relative_period", "period": "day", "offset": -1},
        ),
        (
            "production this month",
            {"type": "relative_period", "period": "month", "offset": 0,"range_type": "calendar",},
        ),
        (
            "الإنتاج هذا الشهر",
            {"type": "relative_period", "period": "month", "offset": 0,"range_type": "calendar",},
        ),
        (
            "الإنتاج الشهر اللي فات",
            {"type": "relative_period", "period": "month", "offset": -1,"range_type": "calendar",},
        ),
        (
            "production this year",
            {"type": "relative_period", "period": "year", "offset": 0,"range_type": "calendar",},
        ),
        (
            "الإنتاج السنة الماضية",
            {"type": "relative_period", "period": "year", "offset": -1,"range_type": "calendar",},
        ),
    ],
)
def test_resolve_time_filter_languages(prompt, expected):
    assert resolve_time_filter(prompt) == expected


def test_resolve_time_filter_returns_none_without_date_phrase():
    assert resolve_time_filter("production report") is None
