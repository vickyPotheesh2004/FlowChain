"""Durable worker entrypoint. Run as a separate process in production."""
import time

from app.core.db import SessionLocal
from app.services.queue import claim_one, complete, fail


def run_once() -> bool:
    with SessionLocal() as db:
        job = claim_one(db)
        if not job: return False
        try:
            # Workflow dispatch is deliberately explicit; unknown jobs fail safely.
            if job.workflow_type not in {"investigation", "reconciliation"}:
                raise ValueError(f"Unsupported workflow type: {job.workflow_type}")
            complete(db, job.id)
        except Exception as exc:  # noqa: BLE001
            fail(db, job.id, str(exc))
        return True


def run_forever(poll_seconds: float = 1.0) -> None:
    while True:
        if not run_once(): time.sleep(poll_seconds)


if __name__ == "__main__":
    try:
        run_forever()
    except KeyboardInterrupt:
        print("Flowchain worker stopped cleanly.")
