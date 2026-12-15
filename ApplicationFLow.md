# Flowchain — Application Flow

## 1. Application lifecycle

```mermaid
flowchart TD
 A[User opens Flowchain] --> B[Authenticate]
 B --> C{Authorized?}
 C -- No --> D[Show access error]
 C -- Yes --> E[Load organization dashboard]
 E --> F[View open exceptions]
 F --> G[Open exception or create event]
 G --> H[Validate and normalize event]
 H --> I[Detect / update exception]
 I --> J[Retrieve linked records]
 J --> K[Calculate deterministic impact]
 K --> L[Generate evidence-backed investigation]
 L --> M[Generate constrained recovery options]
 M --> N{Write action required?}
 N -- No --> O[Save recommendation / monitor]
 N -- Yes --> P[Request human approval]
 P --> Q{Approved by authorized user?}
 Q -- No --> R[Reject / expire / revise]
 Q -- Yes --> S[Execute approved adapter action]
 S --> T[Record outcome and audit]
 O --> T
 T --> U[Monitor and close exception]
```

## 2. First-time user flow

1. User visits the application.
2. User signs in.
3. Server resolves organization membership and role.
4. User lands on dashboard with seeded/demo data clearly labeled.
5. A concise onboarding panel explains that integrations may be simulated.
6. User opens the flagship sample exception.
7. User reviews evidence, calculations, recommendations and audit history.

Do not create a fake sign-in experience that implies real security. If authentication is mocked in an early UI prototype, label it clearly and replace it before connecting real data.

## 3. Dashboard flow

Dashboard should answer:
- What needs attention?
- What is most urgent?
- What has changed?
- Which suppliers, shipments or materials are exposed?
- What decisions are waiting for approval?

Main actions:
- Filter exceptions.
- Open an exception.
- Create a demo event (authorized users).
- Review pending approvals.
- Navigate to suppliers, shipments, inventory and audit.

## 4. Exception lifecycle

Recommended states:
`NEW -> TRIAGING -> INVESTIGATING -> AWAITING_APPROVAL -> ACTION_QUEUED -> RESOLVING -> RESOLVED`

Alternative terminal/non-success states:
`DISMISSED`, `CANCELLED`, `FAILED`, `NEEDS_INFORMATION`.

Every transition must be validated by the server. Store transition actor, timestamp, prior state, next state and reason. Do not allow arbitrary client-supplied status changes.

## 5. Flagship delayed-material flow

1. Trigger: carrier/supplier event reports revised ETA.
2. Normalize: map source fields to canonical shipment event.
3. Correlate: shipment -> PO line -> supplier -> material -> warehouse.
4. Inventory: retrieve on-hand, reserved, blocked and safety-stock data.
5. Demand: retrieve approved demand/production consumption basis.
6. Impact: calculate coverage and shortage exposure deterministically.
7. Production: identify production orders that depend on the material.
8. Customer exposure: link production orders to delivery commitments if data exists.
9. Alternatives: enumerate allowed options based on constraints.
10. Evaluate: compare lead time, cost, capacity, quality and policy limits.
11. Present: show evidence, assumptions, unknowns and trade-offs.
12. Approve: authorized manager approves/rejects/revises a specific action.
13. Execute: adapter executes only the approved payload.
14. Verify: retrieve resulting state and record actual outcome.

## 6. Recovery recommendation flow

Potential option types:
- expedite current shipment;
- source from approved alternate supplier;
- transfer inventory from another warehouse;
- allocate scarce stock to higher-priority orders;
- revise production sequence;
- renegotiate or update delivery commitment.

A recommendation must not be shown as feasible unless required constraints have been checked. If cost, capacity, supplier qualification or delivery data is missing, label the option `UNVERIFIED` or `NEEDS_INFORMATION`.

## 7. Failure flows

- Invalid event: reject with field-level validation errors.
- Duplicate event: return existing event reference and avoid duplicate side effects.
- Missing linked record: continue with partial investigation and list missing evidence.
- Integration timeout: mark source unavailable; retry within bounded policy.
- LLM/provider failure: retain deterministic results and offer retry; do not block basic exception visibility.
- Approval denied: record decision and do not execute.
- Approval expired or payload changed: require a new approval.
- Write action failure: record error and reconcile actual external state before retrying.
- Unauthorized tenant access: deny and record security event without leaking whether another tenant's record exists.

## 8. Navigation model

Primary navigation:
- Overview
- Exceptions
- Suppliers
- Shipments
- Inventory
- Investigations
- Approvals
- Audit & Governance
- Settings (authorized roles only)

Keep navigation consistent across desktop and mobile. Hide or disable actions based on server-provided permissions, but always enforce permissions server-side.
