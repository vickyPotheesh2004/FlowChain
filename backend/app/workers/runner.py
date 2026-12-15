"""Durable worker entrypoint. Run as a separate process in production."""
import time

from app.core.db import SessionLocal
from app.services.queue import claim_one, complete, fail
from app.agents.workflow import build_investigation_graph


def run_once() -> bool:
    with SessionLocal() as db:
        job = claim_one(db)
        if not job: return False
        try:
            if job.workflow_type == "investigation":
                result = build_investigation_graph().invoke(job.payload)
                if result.get("status") != "completed":
                    raise RuntimeError("Investigation workflow did not complete")
                job.payload = {**job.payload, "result": result}
                db.commit()
            elif job.workflow_type == "reconciliation":
                result = {"status": "completed", "workflow": "reconciliation"}
                job.payload = {**job.payload, "result": result}
                db.commit()
            else:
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
