from datetime import datetime, timedelta, timezone
import uuid

from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.domain.models import WorkflowJob


def enqueue(db: Session, organization_id: uuid.UUID, workflow_type: str, payload: dict, trace_id: str) -> WorkflowJob:
    job = WorkflowJob(organization_id=organization_id, workflow_type=workflow_type, payload=payload, trace_id=trace_id)
    db.add(job); db.commit(); db.refresh(job)
    return job


def claim_one(db: Session, lease_seconds: int = 120) -> WorkflowJob | None:
    now = datetime.now(timezone.utc)
    # Requeue abandoned leases before claiming new work. This makes a process
    # restart recoverable without a separate scheduler.
    db.query(WorkflowJob).filter(WorkflowJob.status == "running", WorkflowJob.lease_until < now).update({WorkflowJob.status: "queued", WorkflowJob.lease_until: None, WorkflowJob.available_at: now}, synchronize_session=False)
    db.flush()
    job = db.scalar(select(WorkflowJob).where(WorkflowJob.status == "queued", WorkflowJob.available_at <= now).order_by(WorkflowJob.created_at).with_for_update(skip_locked=True).limit(1))
    if not job:
        return None
    job.status = "running"; job.attempts += 1; job.lease_until = now + timedelta(seconds=lease_seconds)
    db.commit(); db.refresh(job)
    return job


def complete(db: Session, job_id: uuid.UUID) -> None:
    job = db.get(WorkflowJob, job_id)
    if job: job.status = "succeeded"; job.completed_at = datetime.now(timezone.utc); job.lease_until = None; db.commit()


def fail(db: Session, job_id: uuid.UUID, error: str, max_attempts: int = 3) -> None:
    job = db.get(WorkflowJob, job_id)
    if not job: return
    job.last_error = error[:2000]; job.lease_until = None
    if job.attempts >= max_attempts: job.status = "dead_letter"
    else: job.status = "queued"; job.available_at = datetime.now(timezone.utc) + timedelta(seconds=2 ** job.attempts)
    db.commit()
