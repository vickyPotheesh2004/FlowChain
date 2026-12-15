from datetime import datetime, timezone
import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.workflow import build_investigation_graph
from app.domain.models import ExceptionEvidence, ExceptionRecord, ImpactCalculation, Investigation, InvestigationFinding


def run_investigation(db: Session, organization_id: uuid.UUID, exception_id: uuid.UUID, trace_id: str) -> Investigation:
    exception = db.scalar(select(ExceptionRecord).where(ExceptionRecord.id == exception_id, ExceptionRecord.organization_id == organization_id))
    if not exception:
        raise LookupError("Exception not found")
    evidence_rows = db.scalars(select(ExceptionEvidence).where(ExceptionEvidence.exception_id == exception_id, ExceptionEvidence.organization_id == organization_id)).all()
    evidence = [{"id": str(row.id), "summary": row.content_summary, "classification": row.classification, "source": row.source_record_ref} for row in evidence_rows]
    state = {"trace_id": trace_id, "organization_id": str(organization_id), "exception_id": str(exception_id), "evidence": evidence, "calculations": [], "unknowns": [], "recommendations": []}
    result = build_investigation_graph().invoke(state)
    now = datetime.now(timezone.utc)
    investigation = Investigation(organization_id=organization_id, exception_id=exception_id, workflow_status=result.get("status", "failed"), workflow_version="investigation-v1", trace_id=trace_id, summary="Bounded evidence-first investigation completed", started_at=now, completed_at=now)
    db.add(investigation); db.flush()
    for finding in result.get("findings", []):
        db.add(InvestigationFinding(organization_id=organization_id, investigation_id=investigation.id, finding_type=finding.get("classification", "unknown"), statement=finding.get("statement", ""), classification=finding.get("classification", "unknown"), evidence_refs=finding.get("evidence_refs", [])))
    db.commit(); db.refresh(investigation)
    return investigation
