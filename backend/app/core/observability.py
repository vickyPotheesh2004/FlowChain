import json
import logging
import uuid
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST


class JsonFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        return json.dumps({"level": record.levelname, "message": record.getMessage(), "logger": record.name, "trace_id": getattr(record, "trace_id", None)})


def configure_logging() -> None:
    handler = logging.StreamHandler()
    handler.setFormatter(JsonFormatter())
    root = logging.getLogger("flowchain")
    root.handlers.clear(); root.addHandler(handler); root.setLevel(logging.INFO)


def new_trace_id() -> str:
    return str(uuid.uuid4())


REQUESTS = Counter("flowchain_http_requests_total", "HTTP requests", ["method", "path", "status"])
LATENCY = Histogram("flowchain_http_request_duration_seconds", "HTTP request latency", ["method", "path"])
WORKFLOW_RUNS = Counter("flowchain_workflow_runs_total", "Workflow runs", ["workflow", "status"])


def metrics_payload() -> tuple[bytes, str]:
    return generate_latest(), CONTENT_TYPE_LATEST
