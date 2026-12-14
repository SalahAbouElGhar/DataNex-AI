# tests/test_messages.py
import pytest

from core.messages import MESSAGES, MESSAGES_BY_LANGUAGE, get_message


@pytest.mark.parametrize(
    "code",
    [
        "PROMPT_INVALID",
        "SCHEMA_REQUIRED",
        "SCHEMA_RECEIVED",
        "QUERY_PLAN_INVALID",
        "MEASURE_NOT_MAPPED",
        "NO_RESULT",
        "INTERNAL_ERROR",
        "PROMPT_INJECTION_BLOCKED",
    ],
)
def test_message_exists_in_both_languages(code):
    assert code in MESSAGES_BY_LANGUAGE["ar"]
    assert code in MESSAGES_BY_LANGUAGE["en"]
    assert get_message(code, "ar")
    assert get_message(code, "en")


def test_measure_not_mapped_returns_language_specific_messages():
    arabic_message = get_message("MEASURE_NOT_MAPPED", "ar")
    english_message = get_message("MEASURE_NOT_MAPPED", "en")

    assert "المقياس" in arabic_message
    assert "schema" in english_message.lower()
    assert arabic_message != english_message

def test_unknown_language_falls_back_to_arabic():
    assert (
        get_message("MEASURE_NOT_MAPPED", "fr")
        == get_message("MEASURE_NOT_MAPPED", "ar")
    )

def test_unknown_message_code_returns_internal_error():
    assert (
        get_message("UNKNOWN_CODE", "en")
        == get_message("INTERNAL_ERROR", "en")
    )

def test_legacy_messages_dictionary_remains_available():
    assert MESSAGES["MEASURE_NOT_MAPPED"]
    assert MESSAGES["NO_RESULT"]

def test_schema_no_valid_tables_has_both_languages():

    assert get_message(
        "SCHEMA_NO_VALID_TABLES", "ar"
    ) != get_message(
        "SCHEMA_NO_VALID_TABLES", "en"
    )
def test_unknown_fallback_code_returns_internal_error():
    message = get_message(
        "UNKNOWN_CODE",
        language="en",
        fallback_code="UNKNOWN_FALLBACK",
    )

    assert message == MESSAGES_BY_LANGUAGE["en"]["INTERNAL_ERROR"]