from fastapi.testclient import TestClient

from app import app
from store import generate, migrate


def test_events(tmp_path, monkeypatch):
    monkeypatch.setenv("LAB_DB", str(tmp_path / "test.db"))
    migrate()
    c = TestClient(app)
    e = generate()[0]
    e["text"] = "Bearer supersecret"
    for expected in [True, False]:
        assert c.post("/v1/telemetry/events", json=e).json()["inserted"] == expected
    assert c.post("/v1/telemetry/events", json={}).status_code == 422
    assert c.get("/v1/state/other").status_code == 403
    assert "supersecret" not in c.get("/v1/state/demo").text
    assert generate() == generate(42)
