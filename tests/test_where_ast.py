
from compiler.query_ast import build_ast
from reasoning.sql_reasoning import (
    resolve_where_conditions,
)


def test_build_ast_includes_comparison_conditions():
    query_plan = {
        "intent": "raw",
        "required_tables": ["prod_tbl"],
        "join_plan": None,
        "dimensions": ["factory_id"],
        "measures": ["qty"],
        "aggregation_function": None,
        "has_aggregation": False,
        "group_dimensions": [],
        "having_condition": None,
        "time_filter": None,
        "date_columns": [],
        "order_strategy": None,
        "limit_strategy": None,
        "conditions": [
            {
                "type": "comparison",
                "column": "qty",
                "operator": ">",
                "value": 1000,
            }
        ],
    }

    ast = build_ast(query_plan)

    assert ast["where"] == [
        {
            "type": "comparison",
            "column": "qty",
            "operator": ">",
            "value": 1000,
        }
    ]

def test_resolve_where_conditions_numeric_comparison():
    conditions = resolve_where_conditions(
        "show production where qty > 1000",
        ["factory_id", "qty", "prod_date"],
    )

    assert conditions == [
        {
            "type": "comparison",
            "column": "qty",
            "operator": ">",
            "value": 1000,
        }
    ]


def test_resolve_where_conditions_ignores_unknown_column():
    conditions = resolve_where_conditions(
        "show production where unknown_col > 1000",
        ["factory_id", "qty", "prod_date"],
    )

    assert conditions == []

def test_resolve_where_conditions_ignores_aggregation_comparison():
    conditions = resolve_where_conditions(
        "factories with SUM(qty) > 1000",
        ["factory_id", "qty", "prod_date"],
    )

    assert conditions == []

def test_resolve_where_conditions_english_comparison():
    conditions = resolve_where_conditions(
        "show production where qty greater than 1000",
        ["factory_id", "qty", "prod_date"],
    )

    assert conditions == [
        {
            "type": "comparison",
            "column": "qty",
            "operator": ">",
            "value": 1000,
        }
    ]


def test_resolve_where_conditions_arabic_comparison():
    conditions = resolve_where_conditions(
        "اعرض الإنتاج حيث الكمية أكبر من 1000",
        ["factory_id", "qty", "prod_date"],
    )

    assert conditions == [
        {
            "type": "comparison",
            "column": "qty",
            "operator": ">",
            "value": 1000,
        }
    ]



def test_resolve_where_conditions_multiple_comparisons():
    prompt = "show production where qty > 1000 and qty < 5000"

    conditions = resolve_where_conditions(
        prompt,
        ["qty"]
    )

    assert len(conditions) == 1
    assert conditions[0]["type"] == "logical"
    assert conditions[0]["operator"] == "AND"

    assert conditions[0]["conditions"] == [
        {
            "type": "comparison",
            "column": "qty",
            "operator": ">",
            "value": 1000,
        },
        {
            "type": "comparison",
            "column": "qty",
            "operator": "<",
            "value": 5000,
        },
    ]



def test_build_ast_includes_logical_where_condition():
    logical_condition = {
        "type": "logical",
        "operator": "AND",
        "conditions": [
            {
                "type": "comparison",
                "column": "qty",
                "operator": ">",
                "value": 1000,
            },
            {
                "type": "comparison",
                "column": "qty",
                "operator": "<",
                "value": 5000,
            },
        ],
    }

    query_plan = {
        "intent": "raw",
        "dimensions": [],
        "measures": [],
        "conditions": [logical_condition],
        "required_tables": ["prod_tbl"],
    }

    ast = build_ast(query_plan)

    assert ast["where"] == [logical_condition]

def test_resolve_where_conditions_builds_logical_and():
    conditions = resolve_where_conditions(
        "show production where qty > 1000 and qty < 5000",
        ["qty"],
    )

    assert conditions == [
        {
            "type": "logical",
            "operator": "AND",
            "conditions": [
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": ">",
                    "value": 1000,
                },
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": "<",
                    "value": 5000,
                },
            ],
        }
    ]

def test_resolve_where_conditions_builds_logical_or():
    conditions = resolve_where_conditions(
        "show production where qty > 1000 or qty < 100",
        ["qty"],
    )

    assert conditions == [
        {
            "type": "logical",
            "operator": "OR",
            "conditions": [
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": ">",
                    "value": 1000,
                },
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": "<",
                    "value": 100,
                },
            ],
        }
    ]
def test_resolve_where_conditions_builds_mixed_and_or():
    conditions = resolve_where_conditions(
        "show production where qty > 1000 and qty < 5000 or qty = 7000",
        ["qty"],
    )

    assert conditions == [
        {
            "type": "logical",
            "operator": "OR",
            "conditions": [
                {
                    "type": "logical",
                    "operator": "AND",
                    "conditions": [
                        {
                            "type": "comparison",
                            "column": "qty",
                            "operator": ">",
                            "value": 1000,
                        },
                        {
                            "type": "comparison",
                            "column": "qty",
                            "operator": "<",
                            "value": 5000,
                        },
                    ],
                },
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": "=",
                    "value": 7000,
                },
            ],
        }
    ]

def test_resolve_where_conditions_builds_arabic_logical_and():
    conditions = resolve_where_conditions(
        "اعرض الإنتاج حيث الكمية أكبر من 1000 "
        "و الكمية أقل من 5000",
        ["qty"],
    )

    assert conditions == [
        {
            "type": "logical",
            "operator": "AND",
            "conditions": [
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": ">",
                    "value": 1000,
                },
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": "<",
                    "value": 5000,
                },
            ],
        }
    ]

def test_resolve_where_conditions_builds_arabic_logical_or():
    conditions = resolve_where_conditions(
        "اعرض الإنتاج حيث الكمية أكبر من 1000 "
        "أو الكمية أقل من 100",
        ["qty"],
    )

    assert conditions == [
        {
            "type": "logical",
            "operator": "OR",
            "conditions": [
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": ">",
                    "value": 1000,
                },
                {
                    "type": "comparison",
                    "column": "qty",
                    "operator": "<",
                    "value": 100,
                },
            ],
        }
    ]


def test_build_ast_preserves_calendar_range_type():
    query_plan = {
        "intent": "raw",
        "required_tables": ["prod_tbl"],
        "join_plan": None,
        "dimensions": ["factory_id"],
        "measures": ["qty"],
        "aggregation_function": None,
        "has_aggregation": False,
        "group_dimensions": [],
        "having_condition": None,
        "time_filter": {
            "type": "relative_period",
            "period": "month",
            "offset": 0,
            "range_type": "calendar",
        },
        "date_columns": ["prod_date"],
        "order_strategy": None,
        "limit_strategy": None,
        "conditions": [],
    }

    ast = build_ast(query_plan)

    assert ast["where"] == [
        {
            "type": "relative_period",
            "column": "prod_date",
            "period": "month",
            "offset": 0,
            "range_type": "calendar",
        }
    ]


def test_build_ast_preserves_legacy_time_filter():
    query_plan = {
        "intent": "raw",
        "required_tables": ["prod_tbl"],
        "join_plan": None,
        "dimensions": ["factory_id"],
        "measures": ["qty"],
        "aggregation_function": None,
        "has_aggregation": False,
        "group_dimensions": [],
        "having_condition": None,
        "time_filter": {
            "type": "relative_period",
            "period": "day",
            "offset": 0,
        },
        "date_columns": ["prod_date"],
        "order_strategy": None,
        "limit_strategy": None,
        "conditions": [],
    }

    ast = build_ast(query_plan)

    assert ast["where"] == [
        {
            "type": "relative_period",
            "column": "prod_date",
            "period": "day",
            "offset": 0,
        }
    ]

def test_resolve_where_conditions_uses_hr_column_aliases():
    conditions = resolve_where_conditions(
        "الراتب أكبر من 10000",
        ["employee_id", "department_id", "salary"],
        domain_name="hr",
    )

    assert conditions == [
        {
            "type": "comparison",
            "column": "salary",
            "operator": ">",
            "value": 10000,
        }
    ]