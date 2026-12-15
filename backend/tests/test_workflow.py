from app.agents.workflow import build_investigation_graph


def test_investigation_graph_is_bounded_and_evidence_first() -> None:
    result = build_investigation_graph().invoke({
        "trace_id": "trace-test", "organization_id": "org-test", "exception_id": "exc-test",
        "evidence": [{"id": "ev-1", "summary": "Shipment ETA changed"}],
        "calculations": [{"statement": "Coverage is 5.00 days", "evidence_refs": ["ev-1"]}],
        "unknowns": ["Carrier recovery cost"],
    })
    assert result["status"] == "completed"
    assert [x["classification"] for x in result["findings"]] == ["fact", "calculation"]
    assert "Carrier recovery cost" in result["unknowns"]
    assert "Supplier record unavailable" in result["unknowns"]
