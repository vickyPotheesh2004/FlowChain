import hashlib
import json
import uuid
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from decimal import Decimal

from fastapi import Depends, FastAPI, Header, HTTPException, WebSocket, WebSocketDisconnect, Query
from fastapi.responses import Response
from time import perf_counter
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.api.deps import Actor, require_actor, require_authenticated_actor
from app.api.schemas import ApprovalDecision, EventCreate, ImpactRequest, RecommendationCreate, LoginRequest, ManualDataCreate
from app.core.config import get_settings, validate_runtime_configuration
from app.core.db import Base, engine, get_db
from app.domain.models import (
    ApprovalRequest, AuditEvent, DemandRecord, ExceptionEvidence, ExceptionRecord,
    Organization, OrganizationMembership, PurchaseOrder, Shipment, SupplyChainEvent,
    User, InventoryBalance, Material, Warehouse, Supplier, Investigation, Recommendation,
)
from app.seed import seed_demo
from app.services.impact import calculate_impact
from app.ai.provider import provider_status
from app.core.auth import create_access_token, verify_password, decode_access_token
from app.core.observability import configure_logging, new_trace_id, REQUESTS, LATENCY, metrics_payload
from app.services.investigation import run_investigation
from app.services.recovery import plan_recovery

settings = get_settings()
configure_logging()


@asynccontextmanager
async def lifespan(_: FastAPI):
    validate_runtime_configuration(settings)
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    try:
        seed_demo(db)
    finally:
        db.close()
    yield


app = FastAPI(title="Flowchain API", version="0.1.0", lifespan=lifespan)


class TraceMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request, call_next):
        trace_id = request.headers.get("X-Trace-Id", new_trace_id())
        started = perf_counter()
        response = await call_next(request)
        path = request.url.path[:100]
        REQUESTS.labels(request.method, path, str(response.status_code)).inc()
        LATENCY.labels(request.method, path).observe(perf_counter() - started)
        response.headers["X-Trace-Id"] = trace_id
        return response


app.add_middleware(TraceMiddleware)


@app.get("/metrics", include_in_schema=False)
def metrics() -> Response:
    body, content_type = metrics_payload()
    return Response(content=body, media_type=content_type)
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origin_list, allow_credentials=True, allow_methods=["*"], allow_headers=["*"])


def audit(db: Session, actor: Actor, action: str, entity_type: str, entity_id: uuid.UUID | None, trace_id: str, reason: str | None = None) -> None:
    db.add(AuditEvent(organization_id=actor.organization_id, actor_user_id=actor.user_id, action=action, entity_type=entity_type, entity_id=entity_id, trace_id=trace_id, reason=reason))


def utc_aware(value: datetime) -> datetime:
    return value.replace(tzinfo=timezone.utc) if value.tzinfo is None else value.astimezone(timezone.utc)


@app.get("/health")
def health() -> dict:
    model = provider_status()
    return {"status": "ok", "environment": settings.environment, "ai_provider": {"available": model.available, "provider": model.provider, "model": model.model, "reason": model.reason}}


@app.post(f"{settings.api_prefix}/auth/login")
def login(payload: LoginRequest, db: Session = Depends(get_db)) -> dict:
    user = db.scalar(select(User).where(User.email == payload.email))
    if not user or not user.password_hash or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=401, detail={"code": "INVALID_CREDENTIALS", "message": "Invalid credentials"})
    membership = db.scalar(select(OrganizationMembership).where(OrganizationMembership.user_id == user.id, OrganizationMembership.status == "active"))
    if not membership:
        raise HTTPException(status_code=403, detail={"code": "NO_ACTIVE_ORGANIZATION", "message": "No active organization membership"})
    return {"access_token": create_access_token(user.id, membership.organization_id, membership.role), "token_type": "bearer", "expires_in_minutes": settings.access_token_minutes}  # nosec B105 - protocol token type, not a secret


@app.get(f"{settings.api_prefix}/me")
def me(actor: Actor = Depends(require_authenticated_actor)) -> dict:
    return {"user_id": str(actor.user_id), "organization_id": str(actor.organization_id), "role": actor.role.value}


@app.get(f"{settings.api_prefix}/dashboard")
def dashboard(q: str | None = Query(default=None, max_length=100), db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    stmt = select(ExceptionRecord).where(ExceptionRecord.organization_id == actor.organization_id)
    if q and q.strip():
        term = f"%{q.strip()}%"
        stmt = stmt.where(ExceptionRecord.exception_ref.ilike(term) | ExceptionRecord.title.ilike(term) | ExceptionRecord.severity.ilike(term) | ExceptionRecord.status.ilike(term))
    rows = db.scalars(stmt.order_by(ExceptionRecord.created_at.desc()).limit(100)).all()
    items = [{"id": str(r.id), "ref": r.exception_ref, "title": r.title, "description": r.description, "severity": r.severity, "status": r.status, "created_at": r.created_at.isoformat(), "data_classification": "manual" if r.exception_ref.startswith("MAN-") else "synthetic"} for r in rows]
    return {"environment": settings.environment, "total": len(items), "open_exceptions": len([r for r in rows if r.status not in {"RESOLVED", "DISMISSED", "CANCELLED"}]), "exceptions": items}


@app.post(f"{settings.api_prefix}/manual-data")
def create_manual_data(payload: ManualDataCreate, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    trace_id = str(uuid.uuid4())
    source_event_id = payload.source_event_id or f"MAN-{uuid.uuid4().hex[:12].upper()}"
    existing = db.scalar(select(SupplyChainEvent).where(SupplyChainEvent.organization_id == actor.organization_id, SupplyChainEvent.source_system == "manual", SupplyChainEvent.source_event_id == source_event_id))
    if existing:
        return {"event_id": str(existing.id), "reference": source_event_id, "duplicate": True, "trace_id": trace_id}
    now = datetime.now(timezone.utc)
    event = SupplyChainEvent(organization_id=actor.organization_id, event_type=payload.event_type, source_system="manual", source_event_id=source_event_id, entity_type="manual_record", entity_id=None, occurred_at=now, payload=payload.payload | {"name": payload.name, "description": payload.description, "severity": payload.severity}, classification="manual", processing_status="accepted")
    db.add(event); db.flush()
    exception = ExceptionRecord(organization_id=actor.organization_id, exception_ref=source_event_id, exception_type=payload.event_type, title=payload.name, description=payload.description, severity=payload.severity, status="NEW", primary_entity_type="manual_record", primary_entity_id=event.id)
    db.add(exception); db.flush()
    db.add(ExceptionEvidence(organization_id=actor.organization_id, exception_id=exception.id, evidence_type="manual", source_entity_type="supply_chain_event", source_entity_id=event.id, source_system="manual", source_record_ref=source_event_id, observed_at=now, content_summary=payload.description, classification="fact"))
    audit(db, actor, "manual_data.created", "exception", exception.id, trace_id)
    db.commit()
    return {"event_id": str(event.id), "exception_id": str(exception.id), "reference": exception.exception_ref, "duplicate": False, "trace_id": trace_id}


@app.websocket("/api/v1/dashboard/stream")
async def dashboard_stream(websocket: WebSocket) -> None:
    """Push dashboard snapshots; the client may reconnect on network failure."""
    token = websocket.query_params.get("token")
    if not token:
        await websocket.close(code=1008, reason="Authentication required")
        return
    try:
        claims = decode_access_token(token)
        organization_id = uuid.UUID(claims["org"])
    except (KeyError, ValueError, HTTPException):
        await websocket.close(code=1008, reason="Invalid authentication")
        return
    await websocket.accept()
    try:
        while True:
            with next(get_db()) as db:
                rows = db.scalars(select(ExceptionRecord).where(ExceptionRecord.organization_id == organization_id).order_by(ExceptionRecord.created_at.desc()).limit(20)).all()
                await websocket.send_json({"updated_at": datetime.now(timezone.utc).isoformat(), "open_exceptions": len([r for r in rows if r.status not in {"RESOLVED", "DISMISSED", "CANCELLED"}]), "exceptions": [{"id": str(r.id), "ref": r.exception_ref, "title": r.title, "description": r.description, "severity": r.severity, "status": r.status, "data_classification": "manual" if r.exception_ref.startswith("MAN-") else "synthetic"} for r in rows]})
            import asyncio
            await asyncio.sleep(15)
    except (WebSocketDisconnect, RuntimeError):
        return


@app.post(f"{settings.api_prefix}/events")
def ingest_event(payload: EventCreate, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    trace_id = str(uuid.uuid4())
    existing = db.scalar(select(SupplyChainEvent).where(SupplyChainEvent.organization_id == actor.organization_id, SupplyChainEvent.source_system == payload.source_system, SupplyChainEvent.source_event_id == payload.source_event_id))
    if existing:
        return {"event_id": str(existing.id), "duplicate": True, "status": existing.processing_status, "trace_id": trace_id}
    event = SupplyChainEvent(organization_id=actor.organization_id, **payload.model_dump())
    db.add(event); db.flush()
    exception_id = None
    if payload.event_type in {"shipment_delay", "eta_change"}:
        ref = f"EX-{datetime.now(timezone.utc):%Y%m%d}-{str(event.id)[:8].upper()}"
        exception = ExceptionRecord(organization_id=actor.organization_id, exception_ref=ref, exception_type="shipment_delay", title="Shipment delay detected", description="A shipment ETA changed beyond the expected delivery date.", severity="critical", status="NEW", primary_entity_type=payload.entity_type, primary_entity_id=payload.entity_id)
        db.add(exception); db.flush(); exception_id = exception.id
        db.add(ExceptionEvidence(organization_id=actor.organization_id, exception_id=exception.id, evidence_type="event", source_entity_type="supply_chain_event", source_entity_id=event.id, source_system=payload.source_system, source_record_ref=payload.source_event_id, observed_at=payload.occurred_at, content_summary="Shipment delay event received from source adapter.", classification="fact"))
        event.processing_status = "exception_created"
    audit(db, actor, "event.ingested", "supply_chain_event", event.id, trace_id)
    db.commit()
    return {"event_id": str(event.id), "exception_id": str(exception_id) if exception_id else None, "duplicate": False, "trace_id": trace_id}


@app.get(f"{settings.api_prefix}/exceptions")
def exceptions(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.scalars(select(ExceptionRecord).where(ExceptionRecord.organization_id == actor.organization_id).order_by(ExceptionRecord.created_at.desc())).all()
    return [{"id": str(r.id), "ref": r.exception_ref, "type": r.exception_type, "title": r.title, "severity": r.severity, "status": r.status, "created_at": r.created_at.isoformat()} for r in rows]


@app.get(f"{settings.api_prefix}/exceptions/{{exception_id}}")
def exception_detail(exception_id: uuid.UUID, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    row = db.scalar(select(ExceptionRecord).where(ExceptionRecord.id == exception_id, ExceptionRecord.organization_id == actor.organization_id))
    if not row:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Exception not found"})
    evidence = db.scalars(select(ExceptionEvidence).where(ExceptionEvidence.exception_id == row.id, ExceptionEvidence.organization_id == actor.organization_id)).all()
    return {"id": str(row.id), "ref": row.exception_ref, "title": row.title, "description": row.description, "severity": row.severity, "status": row.status, "evidence": [{"source": e.source_record_ref, "classification": e.classification, "summary": e.content_summary} for e in evidence]}


@app.post(f"{settings.api_prefix}/exceptions/{{exception_id}}/investigate")
def investigate_exception(exception_id: uuid.UUID, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    trace_id = str(uuid.uuid4())
    try:
        investigation = run_investigation(db, actor.organization_id, exception_id, trace_id)
    except LookupError as exc:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": str(exc)}) from exc
    audit(db, actor, "investigation.completed", "investigation", investigation.id, trace_id)
    db.commit()
    return {"id": str(investigation.id), "exception_id": str(exception_id), "status": investigation.workflow_status, "trace_id": trace_id}


@app.get(f"{settings.api_prefix}/exceptions/{{exception_id}}/recovery-options")
def recovery_options(exception_id: uuid.UUID, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    row = db.scalar(select(ExceptionRecord).where(ExceptionRecord.id == exception_id, ExceptionRecord.organization_id == actor.organization_id))
    if not row:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Exception not found"})
    rows = db.scalars(select(Recommendation).where(Recommendation.exception_id == exception_id, Recommendation.organization_id == actor.organization_id).order_by(Recommendation.created_at.desc())).all()
    if rows:
        options = [{"id": str(r.id), "action_type": r.action_type, "title": r.title, "feasibility": r.constraints_checked.get("feasibility", "UNVERIFIED"), "expected_benefit": r.description, "risks": r.risks.get("items", []), "assumptions": r.assumptions.get("items", []), "missing_information": [], "estimated_cost": str(r.estimated_cost) if r.estimated_cost is not None else None, "status": r.status} for r in rows]
        return {"exception_id": str(exception_id), "options": options, "classification": "SIMULATED"}
    return {"exception_id": str(exception_id), "options": [], "classification": "UNKNOWN", "warning": "Run an investigation to calculate evidence-backed options"}


@app.get(f"{settings.api_prefix}/suppliers")
def suppliers(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.scalars(select(Supplier).where(Supplier.organization_id == actor.organization_id).order_by(Supplier.name)).all()
    return [{"id": str(r.id), "external_ref": r.external_ref, "name": r.name, "approved": r.approved, "status": r.status, "data_classification": "synthetic"} for r in rows]


@app.get(f"{settings.api_prefix}/shipments")
def shipments(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.scalars(select(Shipment).where(Shipment.organization_id == actor.organization_id).order_by(Shipment.current_eta)).all()
    return [{"id": str(r.id), "external_ref": r.external_ref, "status": r.status, "planned_eta": r.planned_eta.isoformat() if r.planned_eta else None, "current_eta": r.current_eta.isoformat() if r.current_eta else None, "data_classification": r.source_classification} for r in rows]


@app.get(f"{settings.api_prefix}/inventory")
def inventory(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.execute(select(InventoryBalance, Material.sku, Warehouse.code).join(Material, Material.id == InventoryBalance.material_id).join(Warehouse, Warehouse.id == InventoryBalance.warehouse_id).where(InventoryBalance.organization_id == actor.organization_id)).all()
    return [{"id": str(r.InventoryBalance.id), "sku": r.sku, "warehouse": r.code, "unit": r.InventoryBalance.unit, "on_hand": str(r.InventoryBalance.on_hand_quantity), "reserved": str(r.InventoryBalance.reserved_quantity), "blocked": str(r.InventoryBalance.blocked_quantity), "safety_stock": str(r.InventoryBalance.safety_stock_quantity), "as_of": r.InventoryBalance.as_of.isoformat()} for r in rows]


@app.post(f"{settings.api_prefix}/impact")
def impact(payload: ImpactRequest, actor: Actor = Depends(require_authenticated_actor)) -> dict:
    result = calculate_impact(**payload.model_dump())
    return {"inputs": payload.model_dump(mode="json"), "units": "input unit / days", "formula_version": result.formula_version, "result": {"usable_inventory": str(result.usable_inventory), "average_daily_demand": str(result.average_daily_demand), "coverage_days": str(result.coverage_days) if result.coverage_days is not None else None, "projected_shortage_units": str(result.projected_shortage_units)}, "warnings": result.warnings, "calculated_at": datetime.now(timezone.utc).isoformat()}


@app.post(f"{settings.api_prefix}/recommendations")
def create_recommendation(payload: RecommendationCreate, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    exception = db.scalar(select(ExceptionRecord).where(ExceptionRecord.id == payload.exception_id, ExceptionRecord.organization_id == actor.organization_id))
    if not exception:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Exception not found"})
    investigation = Investigation(organization_id=actor.organization_id, exception_id=exception.id, workflow_status="completed", workflow_version="deterministic-v1", trace_id=str(uuid.uuid4()), summary="Recommendation created from verified exception context", completed_at=datetime.now(timezone.utc))
    db.add(investigation); db.flush()
    recommendation = Recommendation(organization_id=actor.organization_id, exception_id=exception.id, investigation_id=investigation.id, action_type=payload.action_type, title=payload.title, description=payload.description, action_payload=payload.action_payload, constraints_checked=payload.constraints_checked, assumptions=payload.assumptions, risks=payload.risks, status="proposed")
    db.add(recommendation); audit(db, actor, "recommendation.created", "recommendation", recommendation.id, investigation.trace_id); db.commit()
    return {"id": str(recommendation.id), "status": recommendation.status, "payload": recommendation.action_payload, "trace_id": investigation.trace_id}


@app.post(f"{settings.api_prefix}/recommendations/{{recommendation_id}}/approval")
def request_approval(recommendation_id: uuid.UUID, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    recommendation = db.scalar(select(Recommendation).where(Recommendation.id == recommendation_id, Recommendation.organization_id == actor.organization_id))
    if not recommendation:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Recommendation not found"})
    payload_hash = hashlib.sha256(json.dumps(recommendation.action_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    approval = ApprovalRequest(organization_id=actor.organization_id, recommendation_id=recommendation.id, requested_by=actor.user_id, payload_hash=payload_hash, expires_at=datetime.now(timezone.utc) + timedelta(hours=24), status="pending")
    db.add(approval); recommendation.status = "awaiting_approval"; audit(db, actor, "approval.requested", "approval_request", approval.id, str(uuid.uuid4())); db.commit()
    return {"approval_id": str(approval.id), "status": approval.status, "payload_hash": payload_hash, "expires_at": approval.expires_at.isoformat()}


@app.post(f"{settings.api_prefix}/approvals/{{approval_id}}/decision")
def decide_approval(approval_id: uuid.UUID, payload: ApprovalDecision, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    if actor.role.value not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail={"code": "APPROVAL_FORBIDDEN", "message": "Role cannot approve actions"})
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.id == approval_id, ApprovalRequest.organization_id == actor.organization_id))
    if not approval or approval.status != "pending":
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Pending approval not found"})
    recommendation = db.scalar(select(Recommendation).where(Recommendation.id == approval.recommendation_id, Recommendation.organization_id == actor.organization_id))
    if not recommendation:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Recommendation not found"})
    current_hash = hashlib.sha256(json.dumps(recommendation.action_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if current_hash != approval.payload_hash:
        approval.status = "cancelled"; db.commit()
        raise HTTPException(status_code=409, detail={"code": "PAYLOAD_CHANGED", "message": "Approval payload changed; request a new approval"})
    if utc_aware(approval.expires_at) < datetime.now(timezone.utc):
        approval.status = "expired"; db.commit(); raise HTTPException(status_code=409, detail={"code": "APPROVAL_EXPIRED", "message": "Approval has expired"})
    if approval.requested_by == actor.user_id:
        raise HTTPException(status_code=409, detail={"code": "SEPARATION_OF_DUTIES", "message": "Requester cannot approve their own action"})
    approval.status = payload.decision; approval.reviewed_by = actor.user_id; approval.decision_note = payload.note; approval.decided_at = datetime.now(timezone.utc)
    audit(db, actor, f"approval.{payload.decision}", "approval_request", approval.id, str(uuid.uuid4()), payload.note); db.commit()
    return {"approval_id": str(approval.id), "status": approval.status}


@app.post(f"{settings.api_prefix}/approvals/{{approval_id}}/execute")
def execute_approved_action(approval_id: uuid.UUID, db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> dict:
    if actor.role.value not in {"admin", "manager"}:
        raise HTTPException(status_code=403, detail={"code": "EXECUTION_FORBIDDEN", "message": "Role cannot execute actions"})
    approval = db.scalar(select(ApprovalRequest).where(ApprovalRequest.id == approval_id, ApprovalRequest.organization_id == actor.organization_id))
    if not approval or approval.status != "approved":
        raise HTTPException(status_code=409, detail={"code": "APPROVAL_REQUIRED", "message": "A valid approved request is required"})
    recommendation = db.scalar(select(Recommendation).where(Recommendation.id == approval.recommendation_id, Recommendation.organization_id == actor.organization_id))
    if not recommendation:
        raise HTTPException(status_code=404, detail={"code": "NOT_FOUND", "message": "Recommendation not found"})
    current_hash = hashlib.sha256(json.dumps(recommendation.action_payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    if current_hash != approval.payload_hash or utc_aware(approval.expires_at) < datetime.now(timezone.utc):
        raise HTTPException(status_code=409, detail={"code": "APPROVAL_INVALID", "message": "Approval is expired or payload changed"})
    # This endpoint is a sandbox adapter execution. Live adapters must recheck external state here.
    recommendation.status = "executed"
    audit(db, actor, "approved_action.executed", "recommendation", recommendation.id, str(uuid.uuid4()), "SIMULATED execution")
    db.commit()
    return {"status": "executed", "execution_classification": "SIMULATED", "recommendation_id": str(recommendation.id), "payload_hash": current_hash}


@app.get(f"{settings.api_prefix}/approvals")
def approvals(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.scalars(select(ApprovalRequest).where(ApprovalRequest.organization_id == actor.organization_id).order_by(ApprovalRequest.requested_at.desc())).all()
    return [{"id": str(r.id), "recommendation_id": str(r.recommendation_id), "status": r.status, "payload_hash": r.payload_hash, "requested_at": r.requested_at.isoformat(), "expires_at": r.expires_at.isoformat()} for r in rows]


@app.get(f"{settings.api_prefix}/audit")
def audit_log(db: Session = Depends(get_db), actor: Actor = Depends(require_authenticated_actor)) -> list[dict]:
    rows = db.scalars(select(AuditEvent).where(AuditEvent.organization_id == actor.organization_id).order_by(AuditEvent.created_at.desc()).limit(100)).all()
    return [{"id": str(r.id), "action": r.action, "entity_type": r.entity_type, "entity_id": str(r.entity_id) if r.entity_id else None, "trace_id": r.trace_id, "created_at": r.created_at.isoformat()} for r in rows]

