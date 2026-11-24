from knowledge.business_constants import *
from knowledge.business_keywords import *
from utils.text_utils import contains_any
from core.config import BUSINESS_TERMS

from core.language_rules import (
    ORDERING_WORDS,
    ORDERING_DIRECTIONS,
)
#-----------------------------------------
"""
==========================================================
Business Reasoning Engine
==========================================================

Purpose
-------
Transform business language into business decisions.

This module represents the reasoning layer of DataNex AI.
Its responsibility is to understand what the user wants
from a business perspective and produce a complete
Business Decision.

It answers business questions.

It does not build SQL.

----------------------------------------------------------
Input
----------------------------------------------------------

Reasoning Context

----------------------------------------------------------
Output
----------------------------------------------------------

Business Decision

A Business Decision is the complete set of business
decisions produced by the Business Reasoning Engine,
independent of any database implementation,
database schema, or SQL syntax.

----------------------------------------------------------
Responsibilities
----------------------------------------------------------

This module is responsible for:

    - Understanding the user's business objective.
    - Identifying the primary business entity.
    - Deciding whether business measures are required.
    - Selecting the appropriate business measure.
    - Choosing the appropriate aggregation strategy.
    - Determining how the result should be presented.
    - Applying business defaults when necessary.

----------------------------------------------------------
This module DOES NOT
----------------------------------------------------------

    - Generate SQL.
    - Read database schema directly.
    - Build Query Plans.
    - Compile SQL.
    - Know database tables or columns.
    - Make database-specific decisions.

----------------------------------------------------------
Design Philosophy
----------------------------------------------------------

Facts come in.

Business decisions go out.

Everything else belongs to another layer.

Think before coding.

Design before implementation.

A strong architecture is built one clear decision at a time.
"""
#-----------------------------------------
"""
 The structure of the output should reflect the structure of the reasoning.

Business Reasoning Pipeline
                    User Prompt
                         │
                         ▼
            What does the user want?
                         │
                         ▼
             Business Objective
                         │
                         ▼
        What business entity is involved?
                         │
                         ▼
              Primary Business Entity
                         │
                         ▼
        Does this require business measures?
                   │                 │
                 YES                 NO
                   │                 │
                   ▼                 ▼
         Which measure?         Build Raw Decision
                   │
                   ▼
       Does the measure require aggregation?
                   │
                   ▼
          Which aggregation fits best?
                   │
                   ▼
        How should the result be displayed?
                   │
                   ▼
      Are grouping / ranking / ordering needed?
                   │
                   ▼
         Apply business default decisions
                   │
                   ▼
             Business Decision
-----------------------------------------
"""
#-----------------------------------------
def resolve_business_objective(reasoning_context):
    """
    Determine the user's business objective.

    This is the first business decision produced by the
    Business Reasoning Engine.

    Input:
        Reasoning Context

    Output:
        One of the supported Business Objectives.
    """
    # --------------------------------------------------
    # Decision Rules
    # --------------------------------------------------

    # Rule 1 : Report Intent      -> REPORT
    # Rule 2 : Raw Intent         -> DETAIL
    # Rule 3 : Simple Listing     -> LIST
    # Rule 4 : Single Indicator   -> KPI
    # Rule 5 : Comparison Request -> COMPARISON
    # Rule 6 : Trend Analysis     -> TREND
    # Rule 7 : Business Summary   -> SUMMARY
    # Rule 8 : Default            -> REPORT

    # --------------------------------------------------
    # Implementation
    # --------------------------------------------------

    #  If the user requests aggregated business information
    #  If the user requests transaction-level or raw data
    #  If the user requests a simple business listing without calculations
    #  If the user requests one business indicator or one aggregated value
    #  If the user requests comparison between entities or periods
    #  If the user requests change over time
    #  If the user requests a high-level overview without specific detail
    #  Default
    # --------------------------------------------------

    if not isinstance(reasoning_context, dict):
        return REPORT

    prompt = reasoning_context.get(
        "prompt",
        ""
    )

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return REPORT

    intent = reasoning_facts.get(
        "intent"
    )

    if not isinstance(prompt, str):
        prompt = ""

    if intent == "report":
        return REPORT

    if intent == "raw":
        return DETAIL




    # --------------------------------------------------
    # Rule 2 : Semantic Rules
    # --------------------------------------------------

    clean_prompt = prompt.lower()

    if contains_any(clean_prompt, COMPARISON_KEYWORDS):
        return COMPARISON

    if contains_any(clean_prompt, TREND_KEYWORDS):
        return TREND

    if contains_any(clean_prompt, SUMMARY_KEYWORDS):
        return SUMMARY

    # --------------------------------------------------
    # Rule 3 : Default
    # --------------------------------------------------

    return REPORT

#-----------------------------------------
def build_business_decision(reasoning_context):
    """
    Main entry point for Business Reasoning.
    Build a complete business decision from the reasoning context.

    """

    decision  = {

        # --------------------
        # Identity
        # --------------------

        "business_objective": None,

        "primary_entity": None,

        # --------------------
        # Data
        # --------------------

        "requires_measure": False,

        "measure": None,

        "aggregation": None,

        # --------------------
        # Presentation
        # --------------------

        "display_entities": [],

        "grouping_entities": [],

        "ordering": None,

        "ranking": None,

        # --------------------
        # Constraints
        # --------------------

        "time_filter": None,

        "defaults": {}

    }

    # --------------------------------------------------
    # Identity
    # --------------------------------------------------

    decision["business_objective"] = resolve_business_objective(
        reasoning_context
    )

    decision["primary_entity"] = resolve_primary_entity(
        reasoning_context
    )


    # --------------------------------------------------
    # Data
    # --------------------------------------------------
    decision["requires_measure"] = (
        resolve_requires_measure(
            reasoning_context
        )
    )

    decision["measure"] = resolve_measure(
        reasoning_context
    )

    decision["aggregation"] = resolve_aggregation(
        reasoning_context
    )

    # --------------------------------------------------
    # Presentation
    # --------------------------------------------------

    decision["display_entities"] = resolve_display_entities(
        reasoning_context
    )

    decision["grouping_entities"] = resolve_grouping_entities(
        reasoning_context
    )

    decision["ordering"] = resolve_ordering(
        reasoning_context
    )

    decision["ranking"] =  resolve_ranking(
            reasoning_context
    )


    # --------------------------------------------------
    # Constraints
    # --------------------------------------------------

    decision["time_filter"] = (
        resolve_time_filter(
            reasoning_context
        )
    )

    # --------------------------------------------------
    # Business Defaults
    # --------------------------------------------------

    decision = apply_business_defaults(
        decision
    )

    # --------------------------------------------------
    # Return Business Decision
    # --------------------------------------------------

    return decision
#-----------------------------------------

def resolve_primary_entity(reasoning_context):
    """
    Determine the primary business entity.

    Input
    -----
    reasoning_context
        Complete Reasoning Context.

    Returns
    -------
    str
        Primary business entity.

    None
        If the primary entity cannot be resolved
        unambiguously or input data is invalid.

    Rules
    -----
    - One business grouping dimension -> primary entity.
    - No grouping dimension -> None.
    - Multiple grouping dimensions -> None.
    - Invalid input types -> None.

    Important
    ---------
    Returns a business concept, not a database column.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    business_group_dimensions = (
        reasoning_facts.get(
            "business_group_dimensions"
        )
    )

    if not isinstance(business_group_dimensions, list):
        return None

    if len(business_group_dimensions) == 1:
        primary_entity = business_group_dimensions[0]

        if isinstance(primary_entity, str) and primary_entity.strip():
            return primary_entity

    return None

# -------------------------------------------

def resolve_requires_measure(reasoning_context):
    """
    Determine whether the business request requires
    a business measure.

    Returns
    -------
    True
        When a valid business measure was resolved.

    False
        When no valid business measure was resolved.
    """

    if not isinstance(reasoning_context, dict):
        return False

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return False

    requested_measure = reasoning_facts.get(
        "requested_measure"
    )

    if isinstance(requested_measure, str) and requested_measure.strip():
        return True

    return False


# -------------------------------------------

def resolve_measure(reasoning_context):
    """
    Determine the business measure for the request.

    Input
    -----
    reasoning_context
        Complete Reasoning Context.

    Returns
    -------
    str
        Business measure name.

    None
        If no business measure was resolved
        or input data is invalid.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    requested_measure = reasoning_facts.get(
        "requested_measure"
    )

    if isinstance(requested_measure, str) and requested_measure.strip():
        return requested_measure

    return None


#-----------------------------------------

def resolve_aggregation(reasoning_context):
    """
    Determine the aggregation strategy
    for the requested business measure.

    Returns
    -------
    str
        Business aggregation.

    None
        If no valid aggregation was resolved.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    aggregation_function = reasoning_facts.get(
        "aggregation_function"
    )

    if (
        isinstance(aggregation_function, str)
        and aggregation_function.strip()
    ):
        return aggregation_function

    return None


# -----------------------------------------

def resolve_display_entities(reasoning_context):
    """
    Determine the business entities that should be displayed
    in the final business result.

    Returns business concepts, not database columns.
    """

    if not isinstance(reasoning_context, dict):
        return []

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return []

    business_group_dimensions = (
        reasoning_facts.get(
            "business_group_dimensions"
        )
    )

    if not isinstance(business_group_dimensions, list):
        return []

    return list(business_group_dimensions)
# -----------------------------------------

def resolve_grouping_entities(reasoning_context):
    """
    Determine the business entities that should be used
    for business grouping.

    Returns business concepts, not database columns.
    """

    if not isinstance(reasoning_context, dict):
        return []

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return []

    business_group_dimensions = (
        reasoning_facts.get(
            "business_group_dimensions"
        )
    )

    if not isinstance(business_group_dimensions, list):
        return []

    return list(business_group_dimensions)

# -----------------------------------------
def resolve_time_filter(reasoning_context):
    """
    Determine the business time constraint.

    Returns
    -------
    dict
        Business time decision.

    None
        If no valid time constraint was resolved.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    time_filter = reasoning_facts.get(
        "time_filter"
    )

    if isinstance(time_filter, dict):
        return time_filter

    return None
# -----------------------------------------
def resolve_ranking(reasoning_context):
    """
    Determine the business ranking strategy.

    Returns the resolved ranking strategy
    or None if no valid ranking was resolved.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    ranking_strategy = reasoning_facts.get(
        "ranking_strategy"
    )

    if isinstance(ranking_strategy, dict):
        return ranking_strategy

    return None

def resolve_ordering(reasoning_context):
    """
    Determine the business ordering strategy.

    Returns the resolved ordering strategy
    or None if no valid ordering was resolved.
    """

    if not isinstance(reasoning_context, dict):
        return None

    reasoning_facts = reasoning_context.get(
        "reasoning_facts"
    )

    if not isinstance(reasoning_facts, dict):
        return None

    ordering_strategy = reasoning_facts.get(
        "ordering_strategy"
    )

    if isinstance(ordering_strategy, dict):
        return ordering_strategy

    return None
# -----------------------------------------

def apply_business_defaults(decision):
    """
    Apply business-level default decisions.

    This function does not know database columns
    or SQL syntax.
    """

    # --------------------------------------------------
    # Rule 1 : Report ordering default
    # --------------------------------------------------

    if not decision.get("ranking"):

        if (
            decision.get("business_objective") == REPORT
            and decision.get("requires_measure")
            and decision.get("measure")
            and decision.get("grouping_entities")
            and not decision.get("ordering")
        ):
            decision["ordering"] = {
                "type": "measure_desc"
            }

    # --------------------------------------------------
    # Rule 2 : Detail ordering default
    # --------------------------------------------------

    if (
        decision.get("business_objective") == DETAIL
        and not decision.get("ranking")
        and not decision.get("ordering")
    ):
        decision["ordering"] = {
            "type": "latest"
        }

    return decision

def resolve_ordering_strategy(prompt):

    if not isinstance(prompt, str) or not prompt.strip():
        return None

    prompt = prompt.casefold()

    # Measure ordering: highest / lowest
    for ordering_type in (
        "measure_desc",
        "measure_asc",
    ):
        for keyword in sorted(
            ORDERING_WORDS[ordering_type],
            key=len,
            reverse=True,
        ):
            if keyword.casefold() in prompt:
                return {
                    "type": ordering_type
                }

    # Date ordering: latest / oldest
    for ordering_type in (
        "date_desc",
        "date_asc",
    ):
        for keyword in sorted(
            ORDERING_WORDS[ordering_type],
            key=len,
            reverse=True,
        ):
            if keyword.casefold() in prompt:
                return {
                    "type": ordering_type
                }

    # Explicit column / entity ordering
    for keyword in sorted(
        ORDERING_WORDS["order_trigger"],
        key=len,
        reverse=True,
    ):
        keyword = keyword.casefold()

        position = prompt.find(keyword)

        if position != -1:
            target = prompt[
                position + len(keyword):
            ].strip()

            if not target:
                return None

            break
    else:
        return None

    # Determine ordering direction
    direction = "ASC"

    for direction_type, keywords in ORDERING_DIRECTIONS.items():
        direction_found = False

        for keyword in sorted(
            keywords,
            key=len,
            reverse=True,
        ):
            keyword = keyword.casefold()

            if target.endswith(" " + keyword):
                target = target[:-len(keyword)].strip()
                direction = direction_type
                direction_found = True
                break

        if direction_found:
            break

    # Identify business entity
    normalized_target = target.casefold().strip()

    for entity, aliases in BUSINESS_TERMS.items():
        for alias in aliases:
            if normalized_target == alias.casefold():
                return {
                    "type": "entity",
                    "entity": entity,
                    "direction": direction,
                }

    # Otherwise, treat the target as a column
    return {
        "type": "column",
        "column": normalized_target,
        "direction": direction,
    }