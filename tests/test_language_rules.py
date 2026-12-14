# tests\test_language_rules.py
import pytest

from core.language_rules import detect_prompt_language


@pytest.mark.parametrize(
    "prompt",
    [
        "تقرير الرواتب",
        "أريد إجمالي الإنتاج حسب المصنع",
        "تقرير salary حسب القسم",
    ],
)
def test_detect_prompt_language_returns_arabic(prompt):
    assert detect_prompt_language(prompt) == "ar"


@pytest.mark.parametrize(
    "prompt",
    [
        "salary report",
        "total production by factory",
        "show sales revenue for today",
    ],
)
def test_detect_prompt_language_returns_english(prompt):
    assert detect_prompt_language(prompt) == "en"


@pytest.mark.parametrize(
    "prompt",
    [
        "",
        "   ",
        "12345",
        None,
    ],
)
def test_detect_prompt_language_uses_default_without_text(prompt):
    assert detect_prompt_language(prompt) == "ar"


def test_detect_prompt_language_accepts_custom_default():
    assert detect_prompt_language("", default_language="en") == "en"
def test_detect_mixed_language_prompt():
    prompt = "تقرير total production حسب المصنع"

    assert detect_prompt_language(prompt) == "ar"
def test_detect_language_with_mixed_script_word():
    prompt = "تقرير salary123 حسب المصنع"

    assert detect_prompt_language(prompt) == "ar"
def test_detect_language_with_technical_identifiers():
    prompt = "prod_tbl factory_id salary"

    assert detect_prompt_language(prompt) == "en"