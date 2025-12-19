from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_liveness():
    r = client.get("/health/live")
    assert r.status_code == 200
    assert r.json()["status"] == "live"

def test_readiness():
    r = client.get("/health/ready")
    assert r.status_code in (200, 503)
