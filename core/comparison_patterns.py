
import re

from core.language_rules import COMPARISON_WORDS


def _contains_latin_letters(text):
    return any("a" <= char.lower() <= "z" for char in text)


def _build_patterns(group_name, operator):
    words = COMPARISON_WORDS[group_name]

    english_words = [
        word
        for word in words
        if _contains_latin_letters(word)
    ]

    arabic_words = [
        word
        for word in words
        if not _contains_latin_letters(word)
        and any(char.isalpha() for char in word)
    ]

    patterns = []

    if english_words:
        alternatives = "|".join(
            re.escape(word) for word in english_words
        )
        patterns.append(
            (rf"\b(?:{alternatives})\b", operator)
        )

    if arabic_words:
        alternatives = "|".join(
            re.escape(word) for word in arabic_words
        )
        patterns.append(
            (rf"(?:{alternatives})", operator)
        )

    return patterns


COMPARISON_PATTERNS = []

for group_name, operator in [
    ("GREATER_THAN", ">"),
    ("LESS_THAN", "<"),
    ("AT_LEAST", ">="),
    ("AT_MOST", "<="),
    ("EQUALS", "="),
    ("NOT_EQUALS", "!="),
]:
    COMPARISON_PATTERNS.extend(
        _build_patterns(group_name, operator)
    )
