
# core/language_rules.py

CONDITION_WORDS = {
    "AND": [
        "AND",
        "and",
        "و",
    ],
    "OR": [
        "OR",
        "or",
        "أو",
        "او",
    ],
}
COMPARISON_WORDS = {
    "GREATER_THAN": [
        "greater than",
        "more than",
        "above",
        "over",
        "أكبر من",
        "أعلى من",
        "يزيد عن",
        "تزيد عن",
        "أكثر من",
    ],
    "LESS_THAN": [
        "less than",
        "below",
        "under",
        "أقل من",
        "أدنى من",
        "يقل عن",
        "تقل عن",
    ],
    "AT_LEAST": [
        "at least",
        "no less than",
        "على الأقل",
        "لا يقل عن",
        "لا تقل عن",
    ],
    "AT_MOST": [
        "at most",
        "no more than",
        "على الأكثر",
        "لا يزيد عن",
        "لا تزيد عن",
    ],
    "EQUALS": [
        "=",
        "يساوي",
        "تساوي",
        "يساوى",
    ],
    "NOT_EQUALS": [
        "!=",
        "<>",
        "لا يساوي",
        "لا تساوي",
        "مختلف عن",
    ],
}

LIMIT_WORDS = {
    "first_n": [
        "first",
        "أول",
        "اول",
    ],
    "latest_n": [
        "latest",
        "آخر",
        "اخر",
        "أحدث",
        "احدث",
    ],
    "top_n": [
        "top",
        "أفضل",
        "افضل",
    ],
    "bottom_n": [
        "bottom",
        "أقل",
        "اقل",
    ],
}
