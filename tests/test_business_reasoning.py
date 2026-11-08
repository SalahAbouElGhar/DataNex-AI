from knowledge.business_constants import REPORT, DETAIL

from reasoning.business_reasoning import (
    apply_business_defaults,
    resolve_time_filter,
    resolve_ranking,
)

def test_report_default_ordering_is_measure_desc():
    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": None,
        "ordering": None,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {
        "type": "measure_desc",
    }


def test_report_preserves_explicit_ordering():
    explicit_ordering = {
        "type": "measure_asc",
    }

    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": None,
        "ordering": explicit_ordering,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == explicit_ordering


def test_report_with_ranking_does_not_apply_default_ordering():
    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": {
            "type": "top_n",
            "limit": 3,
        },
        "ordering": None,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] is None


def test_detail_default_ordering_is_latest():
    decision = {
        "business_objective": DETAIL,
        "ranking": None,
        "ordering": None,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {
        "type": "latest",
    }


def test_detail_preserves_explicit_ordering():
    explicit_ordering = {
        "type": "earliest_date",
        "column": "prod_date",
    }

    decision = {
        "business_objective": DETAIL,
        "ranking": None,
        "ordering": explicit_ordering,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == explicit_ordering

def test_resolve_time_filter_returns_existing_filter():
    time_filter = {
        "type": "relative_period",
        "period": "day",
        "offset": 0,
    }

    reasoning_context = {
        "reasoning_facts": {
            "time_filter": time_filter,
        }
    }

    result = resolve_time_filter(reasoning_context)

    assert result == time_filter


def test_resolve_time_filter_preserves_empty_dictionary():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": {},
        }
    }

    result = resolve_time_filter(reasoning_context)

    assert result == {}


def test_resolve_time_filter_returns_none_when_missing():
    reasoning_context = {
        "reasoning_facts": {},
    }

    result = resolve_time_filter(reasoning_context)

    assert result is None


def test_resolve_time_filter_returns_none_when_explicitly_none():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": None,
        }
    }

    result = resolve_time_filter(reasoning_context)

    assert result is None
def test_resolve_ranking_preserves_valid_ranking():
    ranking = {
        "type": "top_n",
        "limit": 3,
    }

    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": ranking,
        }
    }

    result = resolve_ranking(reasoning_context)

    assert result == ranking


def test_resolve_ranking_preserves_empty_dictionary():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": {},
        }
    }

    result = resolve_ranking(reasoning_context)

    assert result == {}


def test_resolve_ranking_returns_none_when_missing():
    reasoning_context = {
        "reasoning_facts": {},
    }

    result = resolve_ranking(reasoning_context)

    assert result is None


def test_resolve_ranking_returns_none_when_explicitly_none():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": None,
        }
    }

    result = resolve_ranking(reasoning_context)

    assert result is None