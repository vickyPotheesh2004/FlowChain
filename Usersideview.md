# Flowchain — User-Side View

## 1. Product experience

Flowchain should feel like a focused enterprise operations workspace. Users should be able to move from a high-level operational signal to the underlying records, impact analysis and governed decision without needing to understand the internal agent architecture.

The UI must distinguish:
- **Verified fact:** retrieved from a source record.
- **Calculated result:** produced by deterministic business logic.
- **AI-generated interpretation:** a hypothesis or explanation.
- **Unknown / unavailable:** required evidence is missing or a connector failed.

Never style an AI hypothesis as a verified fact.

## 2. Personas and permissions

| Role | Read operational data | Investigate | Propose action | Approve action | Configure |
|---|---:|---:|---:|---:|---:|
| Admin | Yes | Yes | Yes | Based on policy | Yes |
| Manager / Approver | Yes | Yes | Yes | Yes, within scope | Limited |
| Operator | Yes | Yes | Yes | No by default | No |
| Analyst / Viewer | Yes | Read-only | No | No | No |

Permissions are illustrative defaults. Implement a permission matrix and server-side checks. Avoid self-approval where policy requires separation of duties.

## 3. Dashboard

Recommended sections:
1. **Operational summary:** open exceptions by severity/status.
2. **Priority queue:** exceptions ranked by transparent rules.
3. **Supplier exposure:** suppliers with active disruptions.
4. **Shipment watchlist:** delayed or ETA-changed shipments.
5. **Inventory risk:** materials with low coverage or projected shortage.
6. **Pending decisions:** approvals awaiting action.
7. **Recent activity:** event and workflow timeline.

Do not invent live metrics. Seeded demo values must be labeled `Demo data`.

## 4. Exception detail page

Suggested layout:
- Header: exception ID, title, severity, status, created/updated times.
- Summary: concise issue statement and affected entity.
- Evidence panel: source records, timestamps and source system labels.
- Impact panel: material, warehouse, coverage, shortage, production exposure.
- Investigation timeline: event -> retrieval -> calculations -> agent findings.
- Recommendations: options with benefits, risks, constraints and unknowns.
- Approval panel: request, reviewer, decision and approved payload.
- Audit panel: actor, tool, operation, timestamp and result.

## 5. Supplier page

Display:
- supplier identity and approved status;
- purchase orders and delivery history;
- on-time delivery metrics with calculation window and denominator;
- open exceptions;
- quality/contract indicators only if data is available;
- evidence and last-updated timestamps.

Do not invent supplier scores. If a score is introduced, show formula, coverage and data completeness.

## 6. Shipment page

Display:
- shipment reference and carrier;
- origin/destination if available;
- planned and latest ETA;
- event timeline;
- associated PO/material;
- affected warehouse and production records;
- connector status and data freshness.

Clearly mark simulated carrier events.

## 7. Inventory page

Display:
- material/SKU;
- warehouse;
- on-hand, reserved, blocked and usable quantity;
- safety stock;
- demand basis;
- coverage calculation;
- inbound replenishment;
- projected shortage and affected orders.

Show units beside every quantity. Warn when units or demand basis are inconsistent.

## 8. Recommendation and approval experience

Each option should show:
- proposed action;
- expected benefit;
- estimated time and cost only when supported;
- constraints checked;
- risks and assumptions;
- missing evidence;
- source references;
- approval status.

Approval UI must summarize the exact action payload. Approval is bound to that payload; any material change invalidates the approval.

## 9. Empty, loading and error states

Design meaningful states for:
- no exceptions;
- no supplier/shipment data;
- integration unavailable;
- partial evidence;
- investigation in progress;
- model provider unavailable;
- no permission;
- action awaiting approval;
- action failed and requires reconciliation.

Never show an infinite spinner for a workflow that has failed. Provide status, trace reference and safe next step.

## 10. Responsive behavior and accessibility

- Desktop: multi-panel operational workspace.
- Tablet: collapsible navigation and stacked detail panels.
- Mobile: prioritize exception summary, impact and approval; avoid dense tables.
- Use semantic headings, keyboard focus, accessible names, non-color status cues and readable contrast.
- Provide table alternatives for charts.
