from fastapi.testclient import TestClient

from app import app
from store import state


def test_console(lab, monkeypatch):
    monkeypatch.setenv("LAB_REVIEWER", "Morgan")
    c = TestClient(app)
    assert c.get("/v1/console/other").status_code == 403
    key = c.get("/v1/console/demo").json()["plans"][0]["id"]
    url = f"/v1/review/demo/{key}/"
    assert (
        c.post(url + "approve", headers={"X-Lab": "console"}).json()["history"][2][
            "actor"
        ]
        == "Morgan"
    )
    assert (
        c.post(url + "rollback", headers={"X-Lab": "console"}).json()["status"]
        == "rolled_back"
    )
    assert state("demo")["resources"]["alice"]["config"] == {}
    assert "triage_seconds" in c.get("/metrics").text
