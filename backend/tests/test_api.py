import uuid
from fastapi.testclient import TestClient

from app.core.db import SessionLocal
from app.domain.models import Organization, User, Recommendation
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
    with TestClient(app) as client:
        token = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        assert client.get("/api/v1/dashboard", headers=headers).status_code == 200
        event = {
            "event_type": "shipment_delay", "source_system": "demo-carrier", "source_event_id": "evt-test-1",
            "entity_type": "shipment", "occurred_at": "2026-01-01T00:00:00Z", "payload": {}, "classification": "synthetic",
        }
        first = client.post("/api/v1/events", json=event, headers=headers)
        second = client.post("/api/v1/events", json=event, headers=headers)
    assert first.status_code == 200
    assert second.json()["duplicate"] is True


def test_dashboard_search_and_manual_data_are_persisted() -> None:
    with TestClient(app) as client:
        token = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        search = client.get("/api/v1/dashboard?q=DEMO-EX-003", headers=headers)
        assert search.status_code == 200
        assert search.json()["total"] >= 1
        created = client.post("/api/v1/manual-data", headers=headers, json={"name": "Manual dock inspection", "description": "Operator observed a receiving delay", "severity": "high", "source_event_id": "manual-test-dashboard-1"})
        assert created.status_code == 200
        assert created.json()["reference"] == "manual-test-dashboard-1"
        found = client.get("/api/v1/dashboard?q=Manual%20dock%20inspection", headers=headers)
        assert found.json()["total"] == 1


def test_forged_identity_headers_cannot_authenticate() -> None:
    with SessionLocal() as db:
        org = db.query(Organization).filter_by(slug="demo-manufacturing").one()
        user = db.query(User).filter_by(identity_provider_subject="demo-admin").one()
    headers = {"X-User-Id": str(user.id), "X-Organization-Id": str(org.id)}
    with TestClient(app) as client:
        response = client.get("/api/v1/dashboard", headers=headers)
    assert response.status_code == 401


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


def test_changed_approval_payload_is_rejected() -> None:
    with TestClient(app) as client:
        token = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        exception_id = client.get("/api/v1/exceptions", headers=headers).json()[0]["id"]
        recommendation = client.post("/api/v1/recommendations", headers=headers, json={"exception_id": exception_id, "action_type": "expedite", "title": "Expedite", "description": "Sandbox action", "action_payload": {"mode": "air"}}).json()
        approval = client.post(f"/api/v1/recommendations/{recommendation['id']}/approval", headers=headers).json()
    with SessionLocal() as db:
        row = db.get(Recommendation, uuid.UUID(recommendation["id"]))
        row.action_payload = {"mode": "air", "changed": True}
        db.commit()
    with TestClient(app) as client:
        response = client.post(f"/api/v1/approvals/{approval['approval_id']}/decision", headers=headers, json={"decision": "rejected"})
    assert response.status_code == 409
    assert response.json()["detail"]["code"] == "PAYLOAD_CHANGED"
