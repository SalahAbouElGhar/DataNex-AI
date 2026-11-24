
import pytest

from reasoning.sql_reasoning import resolve_requested_dimensions


def test_returns_empty_list_when_no_grouping_requested():
    result = resolve_requested_dimensions(
        prompt="total production",
        columns=["factory_id", "prod_id", "qty"],
        date_columns=["prod_date"],
    )

    assert result == []


def test_resolves_requested_factory_dimension():
    result = resolve_requested_dimensions(
        prompt="total production by factory",
        columns=["factory_id", "prod_id", "qty"],
        date_columns=["prod_date"],
    )

    assert result == ["factory_id"]


def test_does_not_add_date_columns_as_dimensions():
    result = resolve_requested_dimensions(
        prompt="total production by date",
        columns=["factory_id", "prod_date", "qty"],
        date_columns=["prod_date"],
    )

    assert "prod_date" not in result
def test_returns_empty_list_when_requested_dimension_is_missing():
    result = resolve_requested_dimensions(
        prompt="total production by factory",
        columns=["prod_id", "qty"],
        date_columns=["prod_date"],
    )

    assert result == []