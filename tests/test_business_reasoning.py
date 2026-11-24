from knowledge.business_constants import REPORT, DETAIL

from reasoning.business_reasoning import (
    apply_business_defaults,
    resolve_time_filter,
    resolve_ranking,
    resolve_primary_entity,
    resolve_measure,
    resolve_aggregation,
    resolve_display_entities,
    resolve_grouping_entities,
    resolve_requires_measure,
    resolve_business_objective,
    build_business_decision,
    resolve_ordering_strategy,
    resolve_ordering,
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
def test_resolve_primary_entity_returns_single_entity():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": ["factory"]
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result == "factory"


def test_resolve_primary_entity_returns_none_when_no_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": []
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None


def test_resolve_primary_entity_returns_none_when_multiple_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": ["factory", "product"]
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None
def test_resolve_primary_entity_returns_none_for_empty_context():
    assert resolve_primary_entity({}) is None


def test_resolve_primary_entity_returns_none_when_facts_are_missing():
    assert resolve_primary_entity({
        "other_context": {}
    }) is None
def test_resolve_measure_returns_requested_measure():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": "production"
        }
    }

    result = resolve_measure(reasoning_context)

    assert result == "production"


def test_resolve_measure_returns_none_when_measure_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_measure(reasoning_context)

    assert result is None


def test_resolve_measure_returns_none_when_facts_are_missing():
    reasoning_context = {}

    result = resolve_measure(reasoning_context)

    assert result is None


def test_resolve_measure_returns_none_when_requested_measure_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": None
        }
    }

    result = resolve_measure(reasoning_context)

    assert result is None
def test_resolve_aggregation_returns_aggregation_function():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": "SUM"
        }
    }

    result = resolve_aggregation(reasoning_context)

    assert result == "SUM"


def test_resolve_aggregation_returns_none_when_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_aggregation(reasoning_context)

    assert result is None


def test_resolve_aggregation_returns_none_when_facts_are_missing():
    result = resolve_aggregation({})

    assert result is None


def test_resolve_aggregation_returns_none_when_value_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": None
        }
    }

    result = resolve_aggregation(reasoning_context)

    assert result is None
def test_resolve_display_entities_returns_group_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": ["factory", "product"]
        }
    }

    result = resolve_display_entities(reasoning_context)

    assert result == ["factory", "product"]


def test_resolve_display_entities_returns_empty_list_when_no_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": []
        }
    }

    assert resolve_display_entities(reasoning_context) == []


def test_resolve_display_entities_returns_empty_list_when_facts_missing():
    assert resolve_display_entities({}) == []


def test_resolve_display_entities_returns_copy_of_dimensions():
    dimensions = ["factory", "product"]

    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": dimensions
        }
    }

    result = resolve_display_entities(reasoning_context)

    assert result == dimensions
    assert result is not dimensions
def test_resolve_grouping_entities_returns_group_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": ["factory", "product"]
        }
    }

    result = resolve_grouping_entities(reasoning_context)

    assert result == ["factory", "product"]


def test_resolve_grouping_entities_returns_empty_list_when_no_dimensions():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": []
        }
    }

    assert resolve_grouping_entities(reasoning_context) == []


def test_resolve_grouping_entities_returns_empty_list_when_facts_missing():
    assert resolve_grouping_entities({}) == []


def test_resolve_grouping_entities_returns_copy_of_dimensions():
    dimensions = ["factory", "product"]

    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": dimensions
        }
    }

    result = resolve_grouping_entities(reasoning_context)

    assert result == dimensions
    assert result is not dimensions

def test_report_applies_default_ordering_when_ranking_is_empty():
    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": {},
        "ordering": None,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {"type": "measure_desc"}


def test_report_applies_default_ordering_when_ordering_is_empty():
    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": None,
        "ordering": {},
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {"type": "measure_desc"}


def test_detail_applies_default_ordering_when_ranking_is_empty():
    decision = {
        "business_objective": DETAIL,
        "ranking": {},
        "ordering": None,
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {"type": "latest"}


def test_detail_applies_default_ordering_when_ordering_is_empty():
    decision = {
        "business_objective": DETAIL,
        "ranking": None,
        "ordering": {},
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] == {"type": "latest"}


def test_resolve_primary_entity_returns_none_when_context_is_none():
    result = resolve_primary_entity(None)

    assert result is None


def test_resolve_primary_entity_returns_none_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None


def test_resolve_primary_entity_returns_none_when_dimensions_are_none():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": None
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None


def test_resolve_primary_entity_returns_none_when_dimensions_are_string():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": "factory"
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None


def test_resolve_primary_entity_returns_none_when_dimensions_are_dict():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": {
                "factory": "Factory"
            }
        }
    }

    result = resolve_primary_entity(reasoning_context)

    assert result is None

def test_resolve_display_entities_returns_empty_list_when_context_is_none():
    result = resolve_display_entities(None)

    assert result == []


def test_resolve_display_entities_returns_empty_list_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_display_entities(reasoning_context)

    assert result == []


def test_resolve_display_entities_returns_empty_list_when_dimensions_are_none():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": None
        }
    }

    result = resolve_display_entities(reasoning_context)

    assert result == []


def test_resolve_display_entities_returns_empty_list_when_dimensions_are_string():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": "factory"
        }
    }

    result = resolve_display_entities(reasoning_context)

    assert result == []


def test_resolve_display_entities_returns_empty_list_when_dimensions_are_dict():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": {
                "factory": "Factory"
            }
        }
    }

    result = resolve_display_entities(reasoning_context)

    assert result == []

def test_resolve_grouping_entities_returns_empty_list_when_context_is_none():
    result = resolve_grouping_entities(None)
    assert result == []


def test_resolve_grouping_entities_returns_empty_list_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_grouping_entities(reasoning_context)
    assert result == []


def test_resolve_grouping_entities_returns_empty_list_when_dimensions_are_none():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": None
        }
    }

    result = resolve_grouping_entities(reasoning_context)
    assert result == []


def test_resolve_grouping_entities_returns_empty_list_when_dimensions_are_string():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": "factory"
        }
    }

    result = resolve_grouping_entities(reasoning_context)
    assert result == []


def test_resolve_grouping_entities_returns_empty_list_when_dimensions_are_dict():
    reasoning_context = {
        "reasoning_facts": {
            "business_group_dimensions": {
                "factory": "Factory"
            }
        }
    }

    result = resolve_grouping_entities(reasoning_context)
    assert result == []

def test_resolve_measure_returns_none_when_context_is_none():
    result = resolve_measure(None)
    assert result is None


def test_resolve_measure_returns_none_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_none_when_measure_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_none_when_measure_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": None
        }
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_none_when_measure_is_empty_string():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": ""
        }
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_measure_when_valid():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": "production"
        }
    }

    result = resolve_measure(reasoning_context)
    assert result == "production"


def test_resolve_measure_returns_none_when_measure_is_integer():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": 123
        }
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_none_when_measure_is_list():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": ["production"]
        }
    }

    result = resolve_measure(reasoning_context)
    assert result is None


def test_resolve_measure_returns_none_when_measure_is_dict():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": {
                "name": "production"
            }
        }
    }

    result = resolve_measure(reasoning_context)
    assert result is None

def test_resolve_requires_measure_returns_false_when_context_is_none():
    result = resolve_requires_measure(None)
    assert result is False


def test_resolve_requires_measure_returns_false_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": None
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_is_empty_string():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": ""
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_true_when_measure_is_valid():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": "production"
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is True


def test_resolve_requires_measure_returns_false_when_measure_is_integer():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": 123
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_is_list():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": ["production"]
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_is_dict():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": {
                "name": "production"
            }
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False


def test_resolve_requires_measure_returns_false_when_measure_contains_only_spaces():
    reasoning_context = {
        "reasoning_facts": {
            "requested_measure": "   "
        }
    }

    result = resolve_requires_measure(reasoning_context)
    assert result is False

def test_resolve_aggregation_returns_none_when_context_is_none():
    result = resolve_aggregation(None)
    assert result is None


def test_resolve_aggregation_returns_none_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": None
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_is_empty_string():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": ""
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_aggregation_when_valid():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": "SUM"
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result == "SUM"


def test_resolve_aggregation_returns_none_when_aggregation_is_integer():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": 123
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_is_list():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": ["SUM"]
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_is_dict():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": {
                "function": "SUM"
            }
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None


def test_resolve_aggregation_returns_none_when_aggregation_contains_only_spaces():
    reasoning_context = {
        "reasoning_facts": {
            "aggregation_function": "   "
        }
    }

    result = resolve_aggregation(reasoning_context)
    assert result is None
def test_resolve_time_filter_returns_none_when_context_is_none():
    result = resolve_time_filter(None)
    assert result is None


def test_resolve_time_filter_returns_none_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None


def test_resolve_time_filter_returns_none_when_time_filter_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None


def test_resolve_time_filter_returns_none_when_time_filter_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": None
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None


def test_resolve_time_filter_returns_empty_dict_when_time_filter_is_empty():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": {}
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result == {}


def test_resolve_time_filter_returns_time_filter_when_valid():
    expected = {
        "type": "today"
    }

    reasoning_context = {
        "reasoning_facts": {
            "time_filter": expected
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result == expected


def test_resolve_time_filter_returns_none_when_time_filter_is_string():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": "today"
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None


def test_resolve_time_filter_returns_none_when_time_filter_is_integer():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": 123
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None


def test_resolve_time_filter_returns_none_when_time_filter_is_list():
    reasoning_context = {
        "reasoning_facts": {
            "time_filter": ["today"]
        }
    }

    result = resolve_time_filter(reasoning_context)
    assert result is None
def test_resolve_ranking_returns_none_when_context_is_none():
    result = resolve_ranking(None)
    assert result is None


def test_resolve_ranking_returns_none_when_reasoning_facts_are_none():
    reasoning_context = {
        "reasoning_facts": None
    }

    result = resolve_ranking(reasoning_context)
    assert result is None


def test_resolve_ranking_returns_none_when_ranking_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_ranking(reasoning_context)
    assert result is None


def test_resolve_ranking_returns_none_when_ranking_is_none():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": None
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result is None


def test_resolve_ranking_returns_empty_dict_when_ranking_is_empty():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": {}
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result == {}


def test_resolve_ranking_returns_ranking_when_valid():
    expected = {
        "type": "top_n",
        "limit": 5
    }

    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": expected
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result == expected


def test_resolve_ranking_returns_none_when_ranking_is_string():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": "top_n"
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result is None


def test_resolve_ranking_returns_none_when_ranking_is_integer():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": 5
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result is None


def test_resolve_ranking_returns_none_when_ranking_is_list():
    reasoning_context = {
        "reasoning_facts": {
            "ranking_strategy": ["top_n"]
        }
    }

    result = resolve_ranking(reasoning_context)
    assert result is None
def test_resolve_business_objective_returns_report_when_context_is_none():
    result = resolve_business_objective(None)
    assert result == REPORT


def test_resolve_business_objective_returns_report_when_reasoning_facts_are_none():
    reasoning_context = {
        "prompt": "show production",
        "reasoning_facts": None
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT


def test_resolve_business_objective_returns_report_when_prompt_is_none():
    reasoning_context = {
        "prompt": None,
        "reasoning_facts": {}
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT


def test_resolve_business_objective_returns_report_when_prompt_is_integer():
    reasoning_context = {
        "prompt": 123,
        "reasoning_facts": {}
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT


def test_resolve_business_objective_returns_report_when_prompt_is_missing():
    reasoning_context = {
        "reasoning_facts": {}
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT


def test_resolve_business_objective_prioritizes_report_intent():
    reasoning_context = {
        "prompt": "compare production between factories",
        "reasoning_facts": {
            "intent": "report"
        }
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT


def test_resolve_business_objective_prioritizes_raw_intent():
    reasoning_context = {
        "prompt": "compare production between factories",
        "reasoning_facts": {
            "intent": "raw"
        }
    }

    result = resolve_business_objective(reasoning_context)
    assert result == DETAIL


def test_resolve_business_objective_defaults_to_report_for_unknown_intent():
    reasoning_context = {
        "prompt": "show production",
        "reasoning_facts": {
            "intent": "unknown"
        }
    }

    result = resolve_business_objective(reasoning_context)
    assert result == REPORT
def test_build_business_decision_handles_none_context():

    decision = build_business_decision(None)

    assert decision["business_objective"] == REPORT
    assert decision["primary_entity"] is None

    assert decision["requires_measure"] is False
    assert decision["measure"] is None
    assert decision["aggregation"] is None

    assert decision["display_entities"] == []
    assert decision["grouping_entities"] == []

    assert decision["ordering"] is None
    assert decision["ranking"] is None

    assert decision["time_filter"] is None
    assert decision["defaults"] == {}
def test_build_business_decision_collects_resolved_values():

    reasoning_context = {
        "prompt": "compare production between factories",
        "reasoning_facts": {
            "intent": "report",
            "business_group_dimensions": ["factory"],
            "requested_measure": "production",
            "aggregation_function": "SUM",
            "ranking_strategy": {
                "type": "top_n",
                "limit": 5
            },
            "time_filter": {
                "type": "today"
            }
        }
    }

    decision = build_business_decision(
        reasoning_context
    )

    assert decision["business_objective"] == REPORT
    assert decision["primary_entity"] == "factory"

    assert decision["requires_measure"] is True
    assert decision["measure"] == "production"
    assert decision["aggregation"] == "SUM"

    assert decision["display_entities"] == ["factory"]
    assert decision["grouping_entities"] == ["factory"]

    assert decision["ranking"] == {
        "type": "top_n",
        "limit": 5
    }

    assert decision["time_filter"] == {
        "type": "today"
    }

    assert decision["ordering"] is None
def test_build_business_decision_applies_report_default():

    reasoning_context = {
        "prompt": "show production by factory",
        "reasoning_facts": {
            "intent": "report",
            "business_group_dimensions": ["factory"],
            "requested_measure": "production",
            "aggregation_function": "SUM"
        }
    }

    decision = build_business_decision(
        reasoning_context
    )

    assert decision["ordering"] == {
        "type": "measure_desc"
    }
def test_build_business_decision_applies_detail_default():

    reasoning_context = {
        "prompt": "show production transactions",
        "reasoning_facts": {
            "intent": "raw"
        }
    }

    decision = build_business_decision(
        reasoning_context
    )

    assert decision["business_objective"] == DETAIL

    assert decision["ordering"] == {
        "type": "latest"
    }

def test_report_does_not_apply_default_without_measure():

    decision = {
        "business_objective": REPORT,
        "requires_measure": False,
        "measure": None,
        "grouping_entities": ["factory"],
        "ranking": None,
        "ordering": None
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] is None


def test_report_does_not_apply_default_without_grouping():

    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": [],
        "ranking": None,
        "ordering": None
    }

    result = apply_business_defaults(decision)

    assert result["ordering"] is None


def test_apply_business_defaults_preserves_other_decision_fields():

    decision = {
        "business_objective": REPORT,
        "requires_measure": True,
        "measure": "total_qty",
        "grouping_entities": ["factory"],
        "ranking": None,
        "ordering": None,
        "aggregation": "SUM",
        "time_filter": {"type": "today"}
    }

    original_fields = {
        key: value
        for key, value in decision.items()
        if key != "ordering"
    }

    result = apply_business_defaults(decision)

    for key, value in original_fields.items():
        assert result[key] == value

def test_resolve_ordering_strategy_detects_measure_desc():
    assert resolve_ordering_strategy(
        "highest production"
    ) == {"type": "measure_desc"}


def test_resolve_ordering_strategy_detects_measure_asc():
    assert resolve_ordering_strategy(
        "lowest production"
    ) == {"type": "measure_asc"}


def test_resolve_ordering_strategy_detects_date_desc():
    assert resolve_ordering_strategy(
        "latest date"
    ) == {"type": "date_desc"}


def test_resolve_ordering_strategy_detects_date_asc():
    assert resolve_ordering_strategy(
        "oldest date"
    ) == {"type": "date_asc"}


def test_resolve_ordering_strategy_defaults_column_to_ascending():
    assert resolve_ordering_strategy(
        "order by name"
    ) == {
        "type": "column",
        "column": "name",
        "direction": "ASC",
    }


def test_resolve_ordering_strategy_detects_column_descending():
    assert resolve_ordering_strategy(
        "order by name descending"
    ) == {
        "type": "column",
        "column": "name",
        "direction": "DESC",
    }


def test_resolve_ordering_strategy_detects_date_column():
    assert resolve_ordering_strategy(
        "sort by prod_date"
    ) == {
        "type": "column",
        "column": "prod_date",
        "direction": "ASC",
    }


def test_resolve_ordering_strategy_detects_factory_entity():
    assert resolve_ordering_strategy(
        "order by factory"
    ) == {
        "type": "entity",
        "entity": "factory",
        "direction": "ASC",
    }


def test_resolve_ordering_strategy_returns_none_for_empty_prompt():
    assert resolve_ordering_strategy("") is None


def test_resolve_ordering_strategy_returns_none_for_none_prompt():
    assert resolve_ordering_strategy(None) is None

def test_resolve_ordering_strategy_detects_column_ascending():
    assert resolve_ordering_strategy(
        "order by name ascending"
    ) == {
        "type": "column",
        "column": "name",
        "direction": "ASC",
    }


def test_resolve_ordering_strategy_detects_entity_descending():
    assert resolve_ordering_strategy(
        "order by factory descending"
    ) == {
        "type": "entity",
        "entity": "factory",
        "direction": "DESC",
    }


def test_resolve_ordering_strategy_detects_sort_by_date_descending():
    assert resolve_ordering_strategy(
        "sort by prod_date descending"
    ) == {
        "type": "column",
        "column": "prod_date",
        "direction": "DESC",
    }


def test_resolve_ordering_strategy_returns_none_without_target():
    assert resolve_ordering_strategy(
        "order by"
    ) is None


def test_resolve_ordering_strategy_detects_arabic_direction():
    assert resolve_ordering_strategy(
        "order by factory تنازلي"
    ) == {
        "type": "entity",
        "entity": "factory",
        "direction": "DESC",
    }

def test_resolve_ordering_returns_valid_strategy():
    reasoning_context = {
        "reasoning_facts": {
            "ordering_strategy": {
                "type": "column",
                "column": "prod_date",
                "direction": "DESC",
            }
        }
    }

    assert resolve_ordering(reasoning_context) == {
        "type": "column",
        "column": "prod_date",
        "direction": "DESC",
    }


def test_resolve_ordering_returns_none_for_invalid_context():
    assert resolve_ordering(None) is None


def test_resolve_ordering_returns_none_without_reasoning_facts():
    assert resolve_ordering({}) is None


def test_resolve_ordering_returns_none_without_strategy():
    assert resolve_ordering({
        "reasoning_facts": {}
    }) is None


def test_resolve_ordering_returns_none_for_invalid_strategy():
    assert resolve_ordering({
        "reasoning_facts": {
            "ordering_strategy": "invalid"
        }
    }) is None

def test_resolve_ordering_returns_none_for_invalid_reasoning_facts():
    reasoning_context = {
        "reasoning_facts": "invalid"
    }

    assert resolve_ordering(reasoning_context) is None
def test_resolve_ordering_strategy_detects_factory_name():
    assert resolve_ordering_strategy(
        "order by factory name"
    ) == {
        "type": "column",
        "column": "factory name",
        "direction": "ASC",
    }