from context.reasoning_context import prepare_reasoning_context


def test_prepare_reasoning_context_preserves_ordering_strategy(monkeypatch):

    ordering_strategy = {
        "type": "column",
        "column": "prod_date",
        "direction": "DESC",
    }

    monkeypatch.setattr(
        "context.reasoning_context.prepare_database_context",
        lambda *args: {"tables": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.prepare_knowledge_context",
        lambda *args: {"measures": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_business_grouping_dimensions",
        lambda *args: []
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_requested_measure",
        lambda *args: None
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_ordering_strategy",
        lambda prompt: ordering_strategy
    )

    result = prepare_reasoning_context(
        prompt="order by prod_date descending",
        schema={},
        domain_config={},
        required_tables=[],
        relationships=[],
        aggregation_function=None,
        group_dimensions=[],
        time_filter=None,
        ranking_strategy=None,
        intent="REPORT",
    )

    assert result["reasoning_facts"]["ordering_strategy"] == ordering_strategy

def test_prepare_reasoning_context_returns_none_when_no_ordering(monkeypatch):

    monkeypatch.setattr(
        "context.reasoning_context.prepare_database_context",
        lambda *args: {"tables": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.prepare_knowledge_context",
        lambda *args: {"measures": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_business_grouping_dimensions",
        lambda *args: []
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_requested_measure",
        lambda *args: None
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_ordering_strategy",
        lambda prompt: None
    )

    result = prepare_reasoning_context(
        prompt="show production report",
        schema={},
        domain_config={},
        required_tables=[],
        relationships=[],
        aggregation_function=None,
        group_dimensions=[],
        time_filter=None,
        ranking_strategy=None,
        intent="REPORT",
    )

    assert result["reasoning_facts"]["ordering_strategy"] is None

def test_prepare_reasoning_context_preserves_existing_reasoning_facts(monkeypatch):

    requested_measure = "total_qty"
    business_dimensions = ["factory"]

    monkeypatch.setattr(
        "context.reasoning_context.prepare_database_context",
        lambda *args: {"tables": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.prepare_knowledge_context",
        lambda *args: {"measures": []}
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_business_grouping_dimensions",
        lambda *args: business_dimensions
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_requested_measure",
        lambda *args: requested_measure
    )

    monkeypatch.setattr(
        "context.reasoning_context.resolve_ordering_strategy",
        lambda prompt: None
    )

    result = prepare_reasoning_context(
        prompt="production report by factory",
        schema={},
        domain_config={},
        required_tables=[],
        relationships=[],
        aggregation_function="SUM",
        group_dimensions=["factory_id"],
        time_filter="TODAY",
        ranking_strategy=None,
        intent="REPORT",
    )

    facts = result["reasoning_facts"]

    assert facts["requested_measure"] == requested_measure
    assert facts["business_group_dimensions"] == business_dimensions
    assert facts["aggregation_function"] == "SUM"
    assert facts["group_dimensions"] == ["factory_id"]
    assert facts["time_filter"] == "TODAY"
    assert facts["ranking_strategy"] is None
    assert facts["ordering_strategy"] is None
    assert facts["intent"] == "REPORT"