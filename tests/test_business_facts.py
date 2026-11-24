
import pytest

from reasoning.business_facts import resolve_business_grouping_dimensions


BUSINESS_TERMS = {
    "factory": ["factory", "factories"],
    "product": ["product", "products"],
}


def test_resolve_business_grouping_dimensions_with_single_match():
    result = resolve_business_grouping_dimensions(
        "show production by factory",
        BUSINESS_TERMS
    )

    assert result == ["factory"]


def test_resolve_business_grouping_dimensions_with_multiple_matches():
    result = resolve_business_grouping_dimensions(
        "show production by factory and product",
        BUSINESS_TERMS
    )

    assert result == ["factory", "product"]


def test_resolve_business_grouping_dimensions_returns_empty_for_no_prompt():
    assert resolve_business_grouping_dimensions(
        "",
        BUSINESS_TERMS
    ) == []


def test_resolve_business_grouping_dimensions_returns_empty_for_no_business_terms():
    assert resolve_business_grouping_dimensions(
        "show production by factory",
        {}
    ) == []


def test_resolve_business_grouping_dimensions_returns_empty_when_no_match():
    assert resolve_business_grouping_dimensions(
        "show production",
        BUSINESS_TERMS
    ) == []


def test_resolve_business_grouping_dimensions_does_not_match_partial_words():
    assert resolve_business_grouping_dimensions(
        "show production",
        BUSINESS_TERMS
    ) == []


def test_resolve_business_grouping_dimensions_does_not_duplicate_dimension():
    business_terms = {
        "factory": ["factory", "factories"],
    }

    result = resolve_business_grouping_dimensions(
        "show factories and factory",
        business_terms
    )

    assert result == ["factory"]
