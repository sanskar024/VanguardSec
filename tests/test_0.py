from fastapi.testclient import TestClient

from app import app


def test_smoke():
    x = {"kind": "iam", "action": "iam:*"}
    assert TestClient(app).post("/smoke", json=x).json() == {
        "incident": "wildcard",
        "mutated": False,
    }
