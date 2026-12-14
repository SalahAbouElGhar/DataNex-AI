# core/sql_rules.py
# --------------------------------------------
# HAVING AGGREGATION FUNCTIONS
# --------------------------------------------

SUPPORTED_HAVING_AGGREGATION_FUNCTIONS = frozenset({
    "SUM",
    "AVG",
    "MIN",
    "MAX",
    "COUNT",
})


# --------------------------------------------
# COMPARISON OPERATORS
# --------------------------------------------

SUPPORTED_COMPARISON_OPERATORS = frozenset({
    "=",
    "!=",
    "<>",
    ">",
    "<",
    ">=",
    "<=",
})


# --------------------------------------------
# LIMIT STRATEGY TYPES
# --------------------------------------------

SUPPORTED_LIMIT_STRATEGY_TYPES = frozenset({
    "top_n",
    "bottom_n",
    "latest_n",
    "first_n",
})


# --------------------------------------------
# RELATIVE PERIODS
# --------------------------------------------

SUPPORTED_LEGACY_RELATIVE_PERIODS = frozenset({
    "day",
    "month",
    "year",
})

SUPPORTED_CALENDAR_RELATIVE_PERIODS = frozenset({
    "month",
    "year",
})


# --------------------------------------------
# RELATIVE OFFSETS
# --------------------------------------------

SUPPORTED_RELATIVE_OFFSETS = frozenset({
    0,
    -1,
})