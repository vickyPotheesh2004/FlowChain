import pytest
from app.ai.contracts import validate_agent_result


def test_agent_contract_requires_evidence_for_facts() -> None:
    with pytest.raises(ValueError):
        validate_agent_result({"findings": [{"classification": "fact", "statement": "Supplier delayed", "evidence_refs": []}]})


def test_agent_contract_allows_explicit_unknown() -> None:
    result = validate_agent_result({"findings": [{"classification": "unknown", "statement": "Cost unavailable"}]})
    assert result.findings[0].classification == "unknown"
