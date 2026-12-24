"""Use a fresh tenant in a disposable PostgreSQL database."""

import os
import uuid

import psycopg

from correlate import detect
from cure import approve, plan
from store import Event, db, generate, ingest, migrate, state, tenant
from workflow import execute, rollback


def probe():
    assert os.environ["LAB_DB"].startswith("postgresql://")
    os.environ["LAB_TENANT"] = "test-" + uuid.uuid4().hex
    migrate()
    for e in generate():
        ingest(Event(**e))
    ctx = detect.invoke({"events": state(tenant())["events"]})
    p = next(p for p in plan(ctx)["plans"] if p["incident"] == "42-0")
    approve(p["id"], "test")
    assert execute(p["id"])["status"] == "verified"
    assert rollback(p["id"], "test")["status"] == "rolled_back"
    try:
        with db() as q:
            q("DELETE FROM events WHERE tenant=?", tenant())
    except psycopg.errors.RaiseException:
        pass
    else:
        raise AssertionError("Mutable event")
    original = tenant()
    os.environ["LAB_TENANT"] = "other-" + uuid.uuid4().hex
    assert not state(tenant())["events"]
    with db() as q:
        assert not q("SELECT id FROM events WHERE tenant=?", original).fetchall()
    print("PostgreSQL checks passed")


if __name__ == "__main__":
    probe()
