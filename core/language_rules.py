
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


ORDERING_WORDS = {
    "measure_desc": [
        "highest",
        "highest production",
        "أعلى",
        "الأعلى",
        "أكبر",
        "الأكبر",
        "من الأعلى إلى الأقل",
    ],

    "measure_asc": [
        "lowest",
        "lowest production",
        "أقل",
        "الأقل",
        "أصغر",
        "الأصغر",
        "من الأقل إلى الأعلى",
    ],

    "date_desc": [
        "latest date",
        "newest date",
        "most recent",
        "latest first",
        "الأحدث تاريخًا",
        "الأحدث أولًا",
        "الأحدث أولا",
        "الأحدث",
    ],

    "date_asc": [
        "oldest date",
        "earliest date",
        "oldest first",
        "الأقدم تاريخًا",
        "الأقدم أولًا",
        "الأقدم اولا",
        "الأسبق",
    ],

    "order_trigger": [
        "order by",
        "sort by",
        "رتب حسب",
        "رتب وفقا",
        "رتب وفقًا",
        "ترتيب حسب",
    ],
}

ORDERING_DIRECTIONS = {
    "ASC": [
        "ascending",
        "asc",
        "تصاعدي",
        "تصاعديًا",
        "تصاعديا",
    ],

    "DESC": [
        "descending",
        "desc",
        "تنازلي",
        "تنازليًا",
        "تنازليا",
    ],
}

def detect_prompt_language(prompt, default_language="ar"):
    """
    Detect the dominant language based on word counts.

    Returns:
        "ar" for Arabic
        "en" for English

    Arabic wins ties to preserve Arabic-first behavior.
    """

    if not isinstance(prompt, str) or not prompt.strip():
        return default_language

    words = prompt.split()

    arabic_words = sum(
        1
        for word in words
        if any(
            "\u0600" <= char <= "\u06FF"
            or "\u0750" <= char <= "\u077F"
            or "\u08A0" <= char <= "\u08FF"
            for char in word
        )
    )

    english_words = sum(
        1
        for word in words
        if any(
            char.isascii() and char.isalpha()
            for char in word
        )
    )

    if arabic_words == 0 and english_words == 0:
        return default_language

    if arabic_words >= english_words:
        return "ar"

    return "en"