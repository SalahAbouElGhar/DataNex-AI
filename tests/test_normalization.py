import pytest

from utils.normalization import (
    normalize_text,
    normalize_candidates,
    normalize_semantic_targets,
    )


@pytest.mark.parametrize(
    "input_text, expected",
    [
        ("  Total Production  ", "total production"),
        ("TOTAL     QTY", "total qty"),
        ("Sales Amount", "sales amount"),
        ("", ""),
        ("     ", ""),
        (None, ""),
        ("production\nreport", "production report"),
        ("production\tqty", "production qty"),
        ("Already normalized", "already normalized"),
    ],
)
def test_normalize_text(input_text, expected):
    assert normalize_text(input_text) == expected


def test_normalize_candidates_normalizes_all_values():
    candidates = [" Qty ", "PRICE", " Amount "]

    assert normalize_candidates(candidates) == [
        "qty",
        "price",
        "amount",
    ]


def test_normalize_candidates_removes_empty_values():
    candidates = ["qty", "", "   ", None, "price"]

    assert normalize_candidates(candidates) == [
        "qty",
        "price",
    ]


def test_normalize_candidates_removes_duplicates():
    candidates = ["Amount", "amount", "AMOUNT"]

    assert normalize_candidates(candidates) == ["amount"]


def test_normalize_candidates_preserves_first_occurrence_order():
    candidates = ["price", "qty", "PRICE", "amount", "QTY"]

    assert normalize_candidates(candidates) == [
        "price",
        "qty",
        "amount",
    ]


def test_normalize_candidates_returns_empty_list_for_none():
    assert normalize_candidates(None) == []


def test_normalize_candidates_returns_empty_list_for_empty_input():
    assert normalize_candidates([]) == []


def test_normalize_candidates_returns_empty_list_when_all_values_are_empty():
    candidates = ["", "   ", None]

    assert normalize_candidates(candidates) == []



def test_normalize_semantic_targets_normalizes_single_target():
    targets = [
        {
            "term": " Total Production ",
            "matches": [" QTY ", "AMOUNT", "qty"],
        }
    ]

    assert normalize_semantic_targets(targets) == [
        {
            "term": "total production",
            "matches": ["qty", "amount"],
        }
    ]


def test_normalize_semantic_targets_normalizes_multiple_targets():
    targets = [
        {
            "term": " Factory ",
            "matches": [" FACTORY_ID "],
        },
        {
            "term": " Product ",
            "matches": ["PROD_ID", " PROD_NAME "],
        },
    ]

    assert normalize_semantic_targets(targets) == [
        {
            "term": "factory",
            "matches": ["factory_id"],
        },
        {
            "term": "product",
            "matches": ["prod_id", "prod_name"],
        },
    ]


def test_normalize_semantic_targets_removes_duplicate_matches():
    targets = [
        {
            "term": "Production",
            "matches": ["qty", "QTY", " Qty "],
        }
    ]

    result = normalize_semantic_targets(targets)

    assert result[0]["matches"] == ["qty"]


def test_normalize_semantic_targets_preserves_target_order():
    targets = [
        {"term": "Sales", "matches": ["sales_amount"]},
        {"term": "Production", "matches": ["qty"]},
    ]

    result = normalize_semantic_targets(targets)

    assert [target["term"] for target in result] == [
        "sales",
        "production",
    ]


def test_normalize_semantic_targets_returns_empty_list_for_none():
    assert normalize_semantic_targets(None) == []


def test_normalize_semantic_targets_returns_empty_list_for_empty_input():
    assert normalize_semantic_targets([]) == []


def test_normalize_semantic_targets_handles_empty_matches():
    targets = [
        {
            "term": "Production",
            "matches": [],
        }
    ]

    assert normalize_semantic_targets(targets) == [
        {
            "term": "production",
            "matches": [],
        }
    ]