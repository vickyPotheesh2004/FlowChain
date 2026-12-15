from fastapi.testclient import TestClient

from app.core.db import SessionLocal
from app.domain.models import Organization, User
from app.main import app


def test_health() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_metrics_endpoint_exposes_request_metrics() -> None:
    with TestClient(app) as client:
        client.get("/health")
        response = client.get("/metrics")
    assert response.status_code == 200
    assert "flowchain_http_requests_total" in response.text


def test_dashboard_requires_membership() -> None:
    with TestClient(app) as client:
        response = client.get("/api/v1/dashboard")
    assert response.status_code == 401


def test_demo_dashboard_and_idempotent_event() -> None:
    with SessionLocal() as db:
        org = db.query(Organization).filter_by(slug="demo-manufacturing").one()
        user = db.query(User).filter_by(identity_provider_subject="demo-admin").one()
    headers = {"X-User-Id": str(user.id), "X-Organization-Id": str(org.id)}
    with TestClient(app) as client:
        assert client.get("/api/v1/dashboard", headers=headers).status_code == 200
        event = {
            "event_type": "shipment_delay", "source_system": "demo-carrier", "source_event_id": "evt-test-1",
            "entity_type": "shipment", "occurred_at": "2026-01-01T00:00:00Z", "payload": {}, "classification": "synthetic",
        }
        first = client.post("/api/v1/events", json=event, headers=headers)
        second = client.post("/api/v1/events", json=event, headers=headers)
    assert first.status_code == 200
    assert second.json()["duplicate"] is True


def test_demo_login_returns_bearer_token() -> None:
    with TestClient(app) as client:
        response = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"})
    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"


def test_dashboard_stream_requires_and_accepts_token() -> None:
    with TestClient(app) as client:
        token = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"}).json()["access_token"]
        with client.websocket_connect(f"/api/v1/dashboard/stream?token={token}") as websocket:
            message = websocket.receive_json()
            assert "exceptions" in message
