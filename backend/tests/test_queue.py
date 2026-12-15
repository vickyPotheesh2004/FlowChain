import uuid
from app.core.db import SessionLocal
from app.domain.models import WorkflowJob
from app.services.queue import claim_one, complete, enqueue, fail
from app.workers.runner import run_once


def test_queue_claim_complete_and_dead_letter() -> None:
    with SessionLocal() as db:
        job = enqueue(db, uuid.uuid4(), "investigation", {"exception_id": "e1"}, "trace-q")
        claimed = claim_one(db)
        assert claimed and claimed.id == job.id and claimed.status == "running"
        complete(db, job.id)
        assert db.get(WorkflowJob, job.id).status == "succeeded"
        bad = enqueue(db, uuid.uuid4(), "unsupported", {}, "trace-bad")
        bad = claim_one(db); bad.attempts = 3; db.commit(); fail(db, bad.id, "unsupported")
        assert db.get(WorkflowJob, bad.id).status == "dead_letter"


def test_worker_executes_investigation_before_success() -> None:
    with SessionLocal() as db:
        job = enqueue(db, uuid.uuid4(), "investigation", {"evidence": [], "calculations": [], "unknowns": []}, "trace-worker")
    assert run_once() is True
    with SessionLocal() as db:
        saved = db.get(WorkflowJob, job.id)
        assert saved.status == "succeeded"
        assert saved.payload["result"]["status"] == "completed"
