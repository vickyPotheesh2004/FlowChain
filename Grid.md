# Flowchain — Application Grid and Screen Inventory

This document defines the page and component inventory. It is not a spreadsheet of fabricated operational data.

## 1. Global application shell

| Area | Component | Purpose |
|---|---|---|
| Global | Sidebar | Primary navigation |
| Global | Top bar | Organization, account and utilities |
| Global | Environment label | Demo / sandbox / live context |
| Global | Notification area | Approval and workflow updates |
| Global | Breadcrumbs | Navigation context |
| Global | Toasts | Server-confirmed action feedback |

## 2. Screen inventory

| Screen ID | Screen | Primary content | Main actions |
|---|---|---|---|
| SCR-001 | Sign in | Authentication | Sign in / sign out |
| SCR-002 | Overview | KPIs, priority queue, trends | Open exception |
| SCR-003 | Exceptions list | Searchable/filterable exception table | Open / assign / filter |
| SCR-004 | Exception detail | Evidence, impact, timeline, options | Investigate / request approval |
| SCR-005 | Investigation detail | Findings, evidence, calculations | Retry / export |
| SCR-006 | Suppliers | Supplier list and performance evidence | Open supplier |
| SCR-007 | Supplier detail | POs, history, open risks | Investigate |
| SCR-008 | Shipments | Shipment list and ETA state | Open shipment |
| SCR-009 | Shipment detail | Tracking events and links | Investigate |
| SCR-010 | Inventory | Stock and coverage by warehouse | Open material |
| SCR-011 | Material detail | Inventory, demand, inbound supply | Review exposure |
| SCR-012 | Recommendations | Candidate recovery options | Compare |
| SCR-013 | Approvals | Pending/decided requests | Approve / reject / request changes |
| SCR-014 | Audit | Immutable-style activity history | Filter / inspect |
| SCR-015 | Settings | Organization and policy configuration | Configure (authorized only) |

## 3. Dashboard grid

Desktop:
- Row 1: open exceptions, critical exceptions, shipments at risk, pending approvals.
- Row 2: priority exception queue (wide) + inventory risk summary.
- Row 3: shipment trend + supplier reliability trend.
- Row 4: recent activity.

Tablet:
- Two-column cards; priority queue full width.

Mobile:
- Single column; priority exceptions first; charts may become compact summaries.

## 4. Exception detail grid

Main column:
1. Exception summary.
2. Impact overview.
3. Evidence and linked records.
4. Investigation timeline.
5. Recovery option comparison.
6. Resolution notes.

Side column:
1. Status and owner.
2. Severity and timestamps.
3. Approval status.
4. Integration freshness.
5. Audit shortcut.

## 5. Data table standards

All tables must define:
- stable row key;
- column labels and units;
- sort allowlist;
- filters;
- pagination;
- loading/empty/error state;
- responsive behavior;
- accessible row/action labels.

Avoid rendering unbounded datasets in the browser.

## 6. Screen-level permissions

The UI may hide unavailable actions, but the API must independently authorize every request. A user with read-only access must not be able to call write endpoints directly.

## 7. Grid implementation order

1. App shell and sign-in.
2. Overview dashboard with demo fixtures.
3. Exceptions list and detail.
4. Evidence and impact panels.
5. Suppliers, shipments and inventory views.
6. Recommendations and approvals.
7. Audit and settings.
8. Responsive and accessibility pass.
