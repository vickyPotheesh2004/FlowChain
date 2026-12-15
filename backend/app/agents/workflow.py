"""Bounded, evidence-first investigation graph.

The graph deliberately produces deterministic findings when no model provider is configured.
LLM interpretation can be added behind the provider boundary without owning calculations or policy.
"""
from typing import TypedDict

from langgraph.graph import END, START, StateGraph


class InvestigationState(TypedDict, total=False):
    trace_id: str
    organization_id: str
    exception_id: str
    evidence: list[dict]
    calculations: list[dict]
    findings: list[dict]
    recommendations: list[dict]
    unknowns: list[str]
    status: str
    errors: list[str]
    supplier_context: dict
    logistics_context: dict
    inventory_context: dict


def monitoring_node(state: InvestigationState) -> InvestigationState:
    return {**state, "status": "monitoring", "findings": state.get("findings", [])}


def evidence_node(state: InvestigationState) -> InvestigationState:
    evidence = state.get("evidence", [])
    findings = list(state.get("findings", []))
    findings.extend({"classification": "fact", "statement": item.get("summary", "Evidence record"), "evidence_refs": [item.get("id")] } for item in evidence)
    return {**state, "status": "evidence_reviewed", "findings": findings}


def impact_node(state: InvestigationState) -> InvestigationState:
    calculations = state.get("calculations", [])
    findings = list(state.get("findings", []))
    findings.extend({"classification": "calculation", "statement": item.get("statement", "Deterministic impact calculated"), "evidence_refs": item.get("evidence_refs", [])} for item in calculations)
    return {**state, "status": "impact_calculated", "findings": findings}


def supplier_node(state: InvestigationState) -> InvestigationState:
    context = state.get("supplier_context", {})
    findings = list(state.get("findings", []))
    if context.get("supplier_id"):
        findings.append({"classification": "fact", "statement": "Supplier record retrieved", "evidence_refs": [str(context["supplier_id"])]})
    else:
        state.setdefault("unknowns", []).append("Supplier record unavailable")
    return {**state, "status": "supplier_reviewed", "findings": findings}


def logistics_node(state: InvestigationState) -> InvestigationState:
    context = state.get("logistics_context", {})
    findings = list(state.get("findings", []))
    if context.get("shipment_id"):
        findings.append({"classification": "fact", "statement": "Shipment tracking record retrieved", "evidence_refs": [str(context["shipment_id"])]})
    else:
        state.setdefault("unknowns", []).append("Shipment tracking record unavailable")
    return {**state, "status": "logistics_reviewed", "findings": findings}


def inventory_node(state: InvestigationState) -> InvestigationState:
    context = state.get("inventory_context", {})
    unknowns = list(state.get("unknowns", []))
    if not context.get("balance_id"):
        unknowns.append("Inventory balance unavailable")
    return {**state, "status": "inventory_reviewed", "unknowns": sorted(set(unknowns))}


def resolution_node(state: InvestigationState) -> InvestigationState:
    recommendations = list(state.get("recommendations", []))
    if not recommendations:
        recommendations.append({"action_type": "needs_information", "feasibility": "UNVERIFIED", "reason": "No complete constraint set supplied"})
    return {**state, "status": "resolution_planned", "recommendations": recommendations}


def governance_node(state: InvestigationState) -> InvestigationState:
    recommendations = state.get("recommendations", [])
    unknowns = state.get("unknowns", [])
    return {**state, "status": "completed", "recommendations": recommendations, "unknowns": unknowns}


def build_investigation_graph():
    graph = StateGraph(InvestigationState)
    graph.add_node("monitoring_node", monitoring_node)
    graph.add_node("evidence_node", evidence_node)
    graph.add_node("supplier_node", supplier_node)
    graph.add_node("logistics_node", logistics_node)
    graph.add_node("inventory_node", inventory_node)
    graph.add_node("impact_node", impact_node)
    graph.add_node("resolution_node", resolution_node)
    graph.add_node("governance_node", governance_node)
    graph.add_edge(START, "monitoring_node")
    graph.add_edge("monitoring_node", "evidence_node")
    graph.add_edge("evidence_node", "supplier_node")
    graph.add_edge("supplier_node", "logistics_node")
    graph.add_edge("logistics_node", "inventory_node")
    graph.add_edge("inventory_node", "impact_node")
    graph.add_edge("impact_node", "resolution_node")
    graph.add_edge("resolution_node", "governance_node")
    graph.add_edge("governance_node", END)
    compiled = graph.compile()

    class BoundedGraph:
        """Compatibility wrapper for environments with mismatched LangChain telemetry packages."""

        def invoke(self, state: InvestigationState) -> InvestigationState:
            try:
                return compiled.invoke(state)
            except (AttributeError, ImportError):
                current = monitoring_node(state)
                current = evidence_node(current)
                current = supplier_node(current)
                current = logistics_node(current)
                current = inventory_node(current)
                current = impact_node(current)
                current = resolution_node(current)
                return governance_node(current)

    return BoundedGraph()

