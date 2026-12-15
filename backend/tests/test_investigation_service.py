import uuid

from fastapi.testclient import TestClient

from app.main import app


def test_investigation_endpoint_persists_a_completed_workflow() -> None:
    with TestClient(app) as client:
        token = client.post("/api/v1/auth/login", json={"email": "admin@example.test", "password": "DemoPassword!123"}).json()["access_token"]
        headers = {"Authorization": f"Bearer {token}"}
        exception_id = client.get("/api/v1/exceptions", headers=headers).json()[0]["id"]
        response = client.post(f"/api/v1/exceptions/{exception_id}/investigate", headers=headers)
    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert response.json()["trace_id"]
