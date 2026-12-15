# Flowchain — Data Schema

## 1. Data modeling principles

- PostgreSQL is the relational source of truth.
- Use UUID primary keys unless a specific external identifier is required.
- Every organization-owned row carries `organization_id`.
- Store timestamps in UTC.
- Store quantities with explicit units; use appropriate decimal/numeric types.
- Preserve source references and data classification.
- Do not store secrets in domain tables.
- Enforce tenant scope in repository queries and, where practical, PostgreSQL row-level security.
- Define foreign keys, indexes, uniqueness and deletion behavior deliberately.

## 2. Core entities

### organizations
- `id UUID PK`
- `name TEXT`
- `slug TEXT UNIQUE`
- `created_at TIMESTAMPTZ`
- `updated_at TIMESTAMPTZ`

### users
- `id UUID PK`
- `identity_provider_subject TEXT UNIQUE`
- `email TEXT`
- `display_name TEXT`
- `created_at TIMESTAMPTZ`
- `updated_at TIMESTAMPTZ`

### organization_memberships
- `id UUID PK`
- `organization_id UUID FK`
- `user_id UUID FK`
- `role ENUM(admin, manager, operator, analyst)`
- `status ENUM(active, invited, suspended)`
- unique `(organization_id, user_id)`

### suppliers
- `id UUID PK`
- `organization_id UUID FK`
- `external_ref TEXT`
- `name TEXT`
- `status TEXT`
- `approved BOOLEAN`
- `created_at`, `updated_at`
- unique `(organization_id, external_ref)`

### materials
- `id UUID PK`
- `organization_id UUID FK`
- `sku TEXT`
- `name TEXT`
- `base_unit TEXT`
- `criticality TEXT`
- unique `(organization_id, sku)`

### warehouses
- `id UUID PK`
- `organization_id UUID FK`
- `code TEXT`
- `name TEXT`
- `location JSONB` (only fields needed; avoid precise personal location)
- unique `(organization_id, code)`

### purchase_orders
- `id UUID PK`
- `organization_id UUID FK`
- `external_ref TEXT`
- `supplier_id UUID FK`
- `status TEXT`
- `ordered_at TIMESTAMPTZ`
- `expected_at TIMESTAMPTZ`
- `currency CHAR(3)` nullable
- unique `(organization_id, external_ref)`

### purchase_order_lines
- `id UUID PK`
- `organization_id UUID FK`
- `purchase_order_id UUID FK`
- `material_id UUID FK`
- `ordered_quantity NUMERIC`
- `unit TEXT`
- `unit_price NUMERIC` nullable
- `received_quantity NUMERIC`
- `expected_at TIMESTAMPTZ`

### shipments
- `id UUID PK`
- `organization_id UUID FK`
- `external_ref TEXT`
- `purchase_order_id UUID FK` nullable
- `supplier_id UUID FK` nullable
- `carrier_name TEXT` nullable
- `status TEXT`
- `planned_eta TIMESTAMPTZ` nullable
- `current_eta TIMESTAMPTZ` nullable
- `source_classification ENUM(synthetic, sandbox, live)`
- unique `(organization_id, external_ref)`

### shipment_events
- `id UUID PK`
- `organization_id UUID FK`
- `shipment_id UUID FK`
- `event_type TEXT`
- `occurred_at TIMESTAMPTZ`
- `description TEXT`
- `source_system TEXT`
- `source_event_id TEXT` nullable
- unique `(organization_id, source_system, source_event_id)` where source_event_id is not null

### inventory_balances
- `id UUID PK`
- `organization_id UUID FK`
- `material_id UUID FK`
- `warehouse_id UUID FK`
- `on_hand_quantity NUMERIC`
- `reserved_quantity NUMERIC`
- `blocked_quantity NUMERIC`
- `safety_stock_quantity NUMERIC`
- `unit TEXT`
- `as_of TIMESTAMPTZ`
- unique `(organization_id, material_id, warehouse_id, as_of)` or a carefully defined current-balance key

### demand_records
- `id UUID PK`
- `organization_id UUID FK`
- `material_id UUID FK`
- `warehouse_id UUID FK` nullable
- `period_start DATE`
- `period_end DATE`
- `quantity NUMERIC`
- `unit TEXT`
- `basis TEXT` (actual, plan, forecast)
- `source_ref TEXT` nullable

### production_orders
- `id UUID PK`
- `organization_id UUID FK`
- `external_ref TEXT`
- `status TEXT`
- `planned_start TIMESTAMPTZ`
- `planned_finish TIMESTAMPTZ`
- `priority TEXT`

### production_order_materials
- `id UUID PK`
- `organization_id UUID FK`
- `production_order_id UUID FK`
- `material_id UUID FK`
- `required_quantity NUMERIC`
- `unit TEXT`
- `required_by TIMESTAMPTZ`

### supply_chain_events
- `id UUID PK`
- `organization_id UUID FK`
- `event_type TEXT`
- `source_system TEXT`
- `source_event_id TEXT` nullable
- `entity_type TEXT`
- `entity_id UUID` nullable
- `occurred_at TIMESTAMPTZ`
- `received_at TIMESTAMPTZ`
- `payload JSONB`
- `classification ENUM(synthetic, sandbox, live)`
- `processing_status TEXT`
- idempotency uniqueness scoped to source

### exceptions
- `id UUID PK`
- `organization_id UUID FK`
- `exception_ref TEXT`
- `exception_type TEXT`
- `title TEXT`
- `description TEXT`
- `severity ENUM(low, medium, high, critical)`
- `status TEXT`
- `primary_entity_type TEXT`
- `primary_entity_id UUID` nullable
- `assigned_user_id UUID FK` nullable
- `created_at`, `updated_at`, `resolved_at`
- unique `(organization_id, exception_ref)`

### exception_evidence
- `id UUID PK`
- `organization_id UUID FK`
- `exception_id UUID FK`
- `evidence_type TEXT`
- `source_entity_type TEXT`
- `source_entity_id UUID` nullable
- `source_system TEXT`
- `source_record_ref TEXT`
- `observed_at TIMESTAMPTZ`
- `content_summary TEXT`
- `classification ENUM(fact, calculation, hypothesis, unknown)`
- `metadata JSONB`

### investigations
- `id UUID PK`
- `organization_id UUID FK`
- `exception_id UUID FK`
- `workflow_status TEXT`
- `workflow_version TEXT`
- `trace_id TEXT`
- `started_at`, `completed_at`
- `summary TEXT` nullable
- `failure_code TEXT` nullable

### investigation_findings
- `id UUID PK`
- `organization_id UUID FK`
- `investigation_id UUID FK`
- `finding_type TEXT`
- `statement TEXT`
- `classification ENUM(fact, calculation, hypothesis, unknown)`
- `confidence NUMERIC` nullable; if used, define calibration method
- `evidence_refs JSONB`
- `created_at TIMESTAMPTZ`

### impact_calculations
- `id UUID PK`
- `organization_id UUID FK`
- `investigation_id UUID FK`
- `calculation_name TEXT`
- `formula_version TEXT`
- `inputs JSONB`
- `result JSONB`
- `warnings JSONB`
- `calculated_at TIMESTAMPTZ`

### recommendations
- `id UUID PK`
- `organization_id UUID FK`
- `exception_id UUID FK`
- `investigation_id UUID FK`
- `action_type TEXT`
- `title TEXT`
- `description TEXT`
- `constraints_checked JSONB`
- `assumptions JSONB`
- `risks JSONB`
- `estimated_cost NUMERIC` nullable
- `currency CHAR(3)` nullable
- `estimated_completion_at TIMESTAMPTZ` nullable
- `status TEXT`
- `action_payload JSONB`
- `created_at TIMESTAMPTZ`

### approval_requests
- `id UUID PK`
- `organization_id UUID FK`
- `recommendation_id UUID FK`
- `requested_by UUID FK`
- `reviewed_by UUID FK` nullable
- `status ENUM(pending, approved, rejected, changes_requested, expired, cancelled)`
- `payload_hash TEXT`
- `decision_note TEXT` nullable
- `requested_at TIMESTAMPTZ`
- `decided_at TIMESTAMPTZ` nullable
- `expires_at TIMESTAMPTZ`

### tool_invocations
- `id UUID PK`
- `organization_id UUID FK`
- `investigation_id UUID FK` nullable
- `tool_name TEXT`
- `operation_class ENUM(read, write)`
- `input_summary JSONB` (redacted)
- `result_summary JSONB` (redacted)
- `status TEXT`
- `trace_id TEXT`
- `started_at`, `completed_at`

### audit_events
- `id UUID PK`
- `organization_id UUID FK`
- `actor_user_id UUID FK` nullable (system actor permitted)
- `action TEXT`
- `entity_type TEXT`
- `entity_id UUID` nullable
- `before_state JSONB` nullable
- `after_state JSONB` nullable
- `reason TEXT` nullable
- `trace_id TEXT`
- `created_at TIMESTAMPTZ`

## 3. Relationships

- Organization has users through memberships and owns all operational records.
- Supplier has purchase orders and may be associated with shipments.
- Purchase order has lines and may have shipments.
- Material has inventory balances, demand records and production-order requirements.
- Shipment has shipment events.
- Supply-chain event may create/update an exception.
- Exception has evidence, investigations and recommendations.
- Investigation has findings, calculations and tool invocations.
- Recommendation may have one or more approval requests.
- All consequential transitions create audit events.

## 4. Indexes and constraints

At minimum:
- Index all `organization_id` columns used in scoped queries.
- Composite indexes for `(organization_id, status, created_at)` on exceptions.
- Index shipment ETA and supplier references.
- Index material/warehouse/as-of for inventory.
- Index event source/idempotency keys.
- Index audit `(organization_id, created_at)`.
- Add check constraints for non-negative quantities where valid.
- Validate unit compatibility in application/domain layer.
- Use transactions for approval + action state changes.
- Define cascade behavior carefully; preserve audit history.

## 5. Data retention and classification

- Synthetic demo data must be labeled.
- Do not store raw supplier email/document content unless required and approved.
- Retain only the minimum data needed for investigation and audit.
- Redact credentials, tokens, personal data and commercially sensitive values from telemetry.
- Define retention and deletion policy before onboarding real customer data.

## 6. Migration requirements

Use Alembic migrations. Every schema change must include:
- forward migration;
- downgrade where safely possible;
- constraints and indexes;
- migration test against a clean database;
- compatibility notes for deployed versions.

This is a logical schema baseline, not a claim that all tables must be implemented in the first sprint. Implement in vertical slices.
