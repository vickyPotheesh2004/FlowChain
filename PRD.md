# Flowchain — Product Requirements Document (PRD)

**Product:** Flowchain  
**Tagline:** Predict. Investigate. Orchestrate.  
**Category:** Agentic AI-Powered Supply Chain Intelligence & Resilience Platform  
**Initial customer segment:** Small and mid-sized manufacturing businesses  
**Document status:** Project baseline — validate assumptions before production use

## 1. Product vision

Flowchain helps manufacturing supply-chain teams detect operational disruptions, understand their causes and downstream consequences, and coordinate evidence-backed recovery decisions. It provides an intelligence layer over fragmented supplier, procurement, inventory and shipment information.

Flowchain is not an ERP replacement, a shipment-only tracker, or an autonomous system that can execute consequential business actions without authorization.

## 2. Problem statement

Manufacturing supply chains depend on suppliers, purchase orders, carriers, warehouses, inventory, production schedules and customer commitments. Relevant information is often fragmented across ERP systems, spreadsheets, tracking services, emails and departmental workflows.

When a supplier misses a delivery, a shipment is delayed, inventory falls unexpectedly, or a purchase order does not match its receipt, teams must manually correlate records to determine:
- What happened and which records support that conclusion?
- Which materials, warehouses, production orders or customer commitments are affected?
- How much time remains before a shortage or service failure?
- Which recovery options are feasible under operational and policy constraints?
- Who must approve an action, and what happened after the decision?

Fragmented investigation increases response time and creates avoidable operational risk. Flowchain aims to bring these signals and decisions into one auditable workflow.

## 3. Goals

1. Ingest and normalize supply-chain events from clearly identified demo/sandbox adapters.
2. Detect defined operational exceptions using explainable rules and measurable models.
3. Correlate exceptions with suppliers, purchase orders, shipments, inventory and production exposure.
4. Calculate operational impact using deterministic, tested business logic.
5. Generate recovery options with evidence, assumptions, trade-offs and confidence limitations.
6. Require human approval for consequential write actions.
7. Maintain traceable records of evidence, agent decisions, tool calls, approvals and outcomes.
8. Provide evaluation datasets and repeatable tests for system quality.

## 4. Non-goals for the initial release

- Replacing an ERP, WMS, TMS, MRP or procurement platform.
- Claiming live enterprise integrations where only simulated adapters exist.
- Fully autonomous supplier selection, purchase ordering, payment, shipment rerouting or inventory movement.
- Guaranteeing delivery dates or predicting disruptions with certainty.
- Optimizing every global supply-chain variable.
- Using an LLM as the source of truth for arithmetic, inventory balances or policy enforcement.
- Multi-tenant enterprise certification before tenant isolation and security have been verified.

## 5. Primary users and jobs-to-be-done

| Persona | Primary job | Flowchain value |
|---|---|---|
| Supply Chain Manager | Understand cross-functional exposure and coordinate response | Unified exception and impact view |
| Procurement Manager | Investigate supplier and PO exceptions | Supplier/PO evidence and alternatives |
| Logistics Manager | Understand shipment delays and ETA changes | Shipment event timeline and affected orders |
| Inventory Manager | Identify shortages and transfer options | Stock coverage and shortage analysis |
| Operations Manager | Protect production and customer commitments | Prioritized impact and approval workflow |
| Analyst / Read-only user | Review trends and investigation evidence | Reports, audit trail and explainable summaries |

Initial release should support role-based access for administrator, manager/approver, operator and read-only analyst. Exact permissions are defined in `schema.md` and `Rules.md`.

## 6. Core workflows

### 6.1 Disruption investigation
1. An event is ingested or manually created.
2. The system validates, deduplicates and normalizes the event.
3. Rules classify the exception and assign severity.
4. Investigation retrieves relevant supplier, PO, shipment, inventory and production records.
5. Deterministic services calculate exposure and time-to-shortage where sufficient data exists.
6. The agent workflow produces a structured investigation with evidence references and explicit unknowns.
7. A human reviews the investigation and selects a permitted next step.
8. The decision, approval and outcome are recorded.

### 6.2 Flagship scenario: delayed critical material
A supplier reports that a critical raw-material delivery will arrive later than the confirmed date.
- Identify the supplier, purchase order, shipment and affected material.
- Retrieve shipment history and supplier performance evidence.
- Check on-hand, reserved and safety-stock quantities by warehouse.
- Calculate available coverage using a documented demand basis.
- Identify production orders and customer commitments exposed to a shortage.
- Compare feasible options such as alternate supply, inter-warehouse transfer, expedited freight or schedule adjustment.
- Present cost/time/risk trade-offs and missing data.
- Request approval before any write operation.
- Monitor the chosen resolution and capture actual outcome.

### 6.3 Initial exception types
- Shipment delay / ETA change
- Supplier delivery failure or reliability deterioration
- Inventory shortage / projected stockout
- Purchase-order versus receipt mismatch
- Demand spike or unusual consumption
- Multi-warehouse allocation or transfer opportunity

## 7. Functional requirements

| ID | Requirement | Priority |
|---|---|---|
| FR-001 | Users can authenticate and access only authorized organization data | P0 |
| FR-002 | Users can view an operational dashboard of open exceptions | P0 |
| FR-003 | Users can create or ingest a supply-chain event | P0 |
| FR-004 | Events are validated, normalized and deduplicated | P0 |
| FR-005 | Users can open an exception and inspect its timeline | P0 |
| FR-006 | Investigations link to source records and evidence | P0 |
| FR-007 | Impact calculations are deterministic and independently tested | P0 |
| FR-008 | Recommendations include assumptions, trade-offs and evidence | P0 |
| FR-009 | Consequential write actions require authorized human approval | P0 |
| FR-010 | Audit records capture actor, action, time, input and result | P0 |
| FR-011 | Users can filter by severity, status, supplier, warehouse and date | P1 |
| FR-012 | Users can view supplier and shipment profiles | P1 |
| FR-013 | Users can view inventory coverage and affected production orders | P1 |
| FR-014 | Users can compare recovery options | P1 |
| FR-015 | Users can export a bounded investigation report | P2 |
| FR-016 | Administrators can configure thresholds and policies | P1 |

## 8. Non-functional requirements

- **Security:** server-side authorization, least privilege, secret isolation, validated inputs, safe tool allowlists.
- **Privacy:** minimize personal data; synthetic data by default; no secrets or sensitive customer data in prompts or logs.
- **Reliability:** idempotent event ingestion; bounded retries; explicit failure states; durable records for long-running workflows.
- **Explainability:** every material finding links to evidence or is marked as an inference/unknown.
- **Performance:** establish baseline targets using the demo dataset; do not claim targets as achieved until measured.
- **Accessibility:** keyboard-operable controls, semantic labels, sufficient contrast and responsive layouts.
- **Maintainability:** typed contracts, modular services, migrations, tests and documented setup.
- **Observability:** structured logs, trace IDs, metrics and agent/tool spans with sensitive data redacted.

## 9. Success metrics

Measure on a labeled evaluation dataset and report actual values:
- Exception detection precision, recall and F1 by exception type.
- Investigation field accuracy and evidence citation coverage.
- Impact calculation correctness against deterministic ground truth.
- Recommendation constraint-compliance rate.
- Human approval policy compliance.
- Tool-call success and failure rate.
- Median and p95 investigation latency.
- Workflow completion and recovery outcome capture rate.

No operational cost reduction, prevented stockout or delivery improvement may be claimed without a real pilot and verified baseline.

## 10. MVP acceptance criteria

The MVP is acceptable when:
1. A user can sign in and see seeded manufacturing supply-chain data.
2. A delayed shipment can be created or ingested and converted into an exception.
3. The exception investigation links supplier, PO, shipment, inventory and production records where available.
4. Coverage and shortage calculations match tested deterministic examples.
5. The system clearly distinguishes verified facts, calculated values, model-generated hypotheses and unknowns.
6. Recovery options are constrained by available data and configured policy.
7. A write action cannot execute without the correct role and explicit approval.
8. Every investigation and tool call is auditable.
9. Automated tests and CI pass.
10. Setup, limitations, demo credentials policy and deployment instructions are documented.

## 11. Assumptions and open questions

- Initial data is synthetic or sandbox data unless a connector is explicitly marked live.
- Initial customer focus is manufacturing; other segments are future extensions.
- Initial deployment is a portfolio/demo environment, not a certified production deployment.
- Forecasting methods, thresholds, service-level objectives and integration vendors require validation.
- Trademark, domain and repository-name availability for Flowchain are not verified by this document.
