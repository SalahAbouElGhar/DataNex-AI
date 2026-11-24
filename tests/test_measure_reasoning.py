from reasoning.measure_reasoning import(
    find_exact_measure_match,
    calculate_measure_evidence )


def test_find_exact_measure_match_returns_measure():
    result = find_exact_measure_match(
        normalized_prompt="show production by factory",
        normalized_measures={
            "production": "qty",
            "sales": "sales_amt",
        },
    )

    assert result == "production"


def test_find_exact_measure_match_returns_none_for_empty_prompt():
    result = find_exact_measure_match(
        normalized_prompt="",
        normalized_measures={"production": "qty"},
    )

    assert result is None


def test_find_exact_measure_match_returns_none_for_empty_measures():
    result = find_exact_measure_match(
        normalized_prompt="show production",
        normalized_measures={},
    )

    assert result is None


def test_find_exact_measure_match_returns_none_when_no_match():
    result = find_exact_measure_match(
        normalized_prompt="show inventory by factory",
        normalized_measures={
            "production": "qty",
            "sales": "sales_amt",
        },
    )

    assert result is None
from reasoning.measure_reasoning import find_synonym_measure_matches


def test_find_synonym_measure_matches_returns_one_match():
    result = find_synonym_measure_matches(
        normalized_prompt="show revenue by factory",
        measure_synonyms={
            "sales": ["sales", "revenue", "income"],
            "production": ["production", "output"],
        },
    )

    assert result == ["sales"]


def test_find_synonym_measure_matches_returns_multiple_matches():
    result = find_synonym_measure_matches(
        normalized_prompt="show revenue and production",
        measure_synonyms={
            "sales": ["sales", "revenue"],
            "production": ["production", "output"],
        },
    )

    assert result == ["sales", "production"]


def test_find_synonym_measure_matches_returns_empty_for_empty_prompt():
    result = find_synonym_measure_matches(
        normalized_prompt="",
        measure_synonyms={
            "sales": ["sales", "revenue"],
        },
    )

    assert result == []


def test_find_synonym_measure_matches_returns_empty_for_empty_synonyms():
    result = find_synonym_measure_matches(
        normalized_prompt="show revenue",
        measure_synonyms={},
    )

    assert result == []


def test_find_synonym_measure_matches_returns_empty_when_no_match():
    result = find_synonym_measure_matches(
        normalized_prompt="show inventory",
        measure_synonyms={
            "sales": ["sales", "revenue"],
            "production": ["production", "output"],
        },
    )

    assert result == []


def test_find_synonym_measure_matches_does_not_duplicate_measure():
    result = find_synonym_measure_matches(
        normalized_prompt="sales revenue income",
        measure_synonyms={
            "sales": ["sales", "revenue", "income"],
        },
    )

    assert result == ["sales"]
def test_calculate_measure_evidence_returns_zero_for_empty_prompt():
    result = calculate_measure_evidence(
        normalized_prompt="",
        measure_name="sales",
        measure_synonyms={
            "sales": ["sales", "revenue"],
        },
    )

    assert result == 0


def test_calculate_measure_evidence_returns_zero_for_empty_measure_name():
    result = calculate_measure_evidence(
        normalized_prompt="show sales",
        measure_name="",
        measure_synonyms={
            "sales": ["sales", "revenue"],
        },
    )

    assert result == 0


def test_calculate_measure_evidence_returns_zero_when_measure_not_found():
    result = calculate_measure_evidence(
        normalized_prompt="show sales",
        measure_name="production",
        measure_synonyms={
            "sales": ["sales", "revenue"],
        },
    )

    assert result == 0


def test_calculate_measure_evidence_returns_one_for_one_match():
    result = calculate_measure_evidence(
        normalized_prompt="show revenue",
        measure_name="sales",
        measure_synonyms={
            "sales": ["sales", "revenue", "income"],
        },
    )

    assert result == 1


def test_calculate_measure_evidence_counts_multiple_matches():
    result = calculate_measure_evidence(
        normalized_prompt="sales revenue income",
        measure_name="sales",
        measure_synonyms={
            "sales": ["sales", "revenue", "income"],
        },
    )

    assert result == 3
def test_calculate_measure_evidence_does_not_count_duplicate_synonyms():
    result = calculate_measure_evidence(
        normalized_prompt="sales revenue",
        measure_name="sales",
        measure_synonyms={
            "sales": ["sales", "revenue", "revenue"],
        },
    )

    assert result == 2