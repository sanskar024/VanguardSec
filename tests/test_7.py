from fastapi.testclient import TestClient

from cure import approve, propose
from gateway import AegisGatewayExecutor, mock
from store import state


def test_adapter(lab):
    p = propose("42-0", "disable_iam_key", "alice")
    approve(p["id"], "reviewer")
    for mode in ["denied", "approval_required", "allowed"]:
        api = mock(b"fixture", mode)
        client = AegisGatewayExecutor(TestClient(api), b"fixture")
        assert client.run(p["id"])["status"] == (
            "verified" if mode == "allowed" else mode
        )
        if mode == "allowed":
            assert client.run(p["id"])["status"] == "verified"
    assert state("demo")["resources"]["alice"]["revision"] == 1
