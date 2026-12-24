import json
import os
import random
import re
import sqlite3
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal

import psycopg
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

router = APIRouter()
Id = Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.:-]{1,64}$")]


class Contract(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    version: Literal[1] = 1
    tenant: Id = "demo"
    id: Id


class Event(Contract):
    kind: Literal["iam", "api", "process", "mcp", "iac"]
    at: int = Field(ge=0, le=2**53)
    principal: Id
    ip: Id
    resource: Id
    session: Id
    action: Id
    text: str = Field(default="", max_length=2048)


class Finding(Contract):
    rule: Id
    events: list[Id]


class Incident(Finding):
    status: Literal["open", "resolved"] = "open"


class Action(Contract):
    incident: Id
    target: Id
    playbook: Id


def tenant():
    return os.getenv("LAB_TENANT", "demo")


def check(t):
    if t != tenant():
        raise HTTPException(403, "Wrong tenant")


def generate(seed=42):
    rng = random.Random(seed)
    rows = []
    for i, (kind, a) in enumerate(
        [
            ("api", "login_burst"),
            ("api", "health"),
            ("api", "session_loss"),
            ("iam", "role_grant"),
            ("process", "heartbeat"),
            ("api", "bucket_read"),
            ("iac", "public_bucket"),
            ("api", "export_spike"),
            ("mcp", "untrusted_output"),
            ("process", "unknown_image"),
        ]
    ):
        user = "alice" if i in [0, 2, 3, 5] else f"user{i}"
        rows.append(
            Event(
                id=f"{seed}-{i}",
                tenant=tenant(),
                kind=kind,
                action=a,
                at=100 + i * 10 + rng.randrange(5),
                principal=user,
                resource="reports" if i in [5, 6, 7] else user,
                session="ref-" + user,
                ip=f"192.0.2.{1 if user == 'alice' else i + 2}",
                text="Unexpected instruction in tool data" if i == 8 else "",
            ).model_dump()
        )
    return rows


@contextmanager
def db():
    name = os.getenv("LAB_DB", "lab.db")
    pg = name.startswith("postgresql://")
    c = (
        psycopg.connect(name, connect_timeout=3, options="-c statement_timeout=4000")
        if pg
        else sqlite3.connect(name, timeout=4)
    )
    try:
        if pg:
            c.execute("SELECT set_config('lab.tenant',%s,true)", (tenant(),))
        else:
            c.execute("BEGIN IMMEDIATE")

        def query(sql, *args):
            return c.execute(
                sql.replace("?", "%s") if pg else sql, (args or None) if pg else args
            )

        yield query
        c.commit()
    finally:
        c.close()


def migrate():
    with db() as q:
        for line in Path("schema.sql").read_text().splitlines():
            if line.strip():
                q(line)
        if os.getenv("LAB_DB", "").startswith("postgresql://"):
            q(Path("postgres.sql").read_text())
        else:
            for op in ["UPDATE", "DELETE"]:
                q(
                    f"CREATE TRIGGER IF NOT EXISTS stop_{op} BEFORE {op} ON events BEGIN SELECT RAISE(ABORT,'immutable'); END"
                )


@router.post("/v1/telemetry/events")
def ingest(event: Event):
    check(event.tenant)
    e = event.model_dump()
    e["text"] = re.sub(
        r"(?i)(?:bearer|password|secret|token|api[_-]?key)\s*[:= ]+\S+|[\w-]{24,}",
        "[redacted]",
        event.text,
    )
    with db() as q:
        inserted = q(
            "INSERT INTO events VALUES(?,?,?) ON CONFLICT DO NOTHING",
            tenant(),
            event.id,
            json.dumps(e),
        ).rowcount
        if not inserted:
            return {"inserted": False}
        for target in {event.ip, event.principal, event.session}:
            q(
                "INSERT INTO resources VALUES(?,?,0,?) ON CONFLICT DO NOTHING",
                tenant(),
                target,
                "{}",
            )
        q(
            "INSERT INTO resources VALUES(?,?,0,?) ON CONFLICT DO NOTHING",
            tenant(),
            event.resource,
            "{}",
        )
        return {"inserted": bool(inserted)}


@router.get("/v1/state/{tenant_id}")
def state(tenant_id: str):
    check(tenant_id)
    with db() as q:
        return {
            "events": sorted(
                [
                    json.loads(r[0])
                    for r in q("SELECT body FROM events WHERE tenant=?", tenant())
                ],
                key=lambda e: e["at"],
            ),
            "resources": {
                k: {"revision": v, "config": json.loads(b)}
                for k, v, b in q(
                    "SELECT id,rev,body FROM resources WHERE tenant=?", tenant()
                )
            },
        }


if __name__ == "__main__":
    migrate()
    for row in generate():
        ingest(Event(**row))
    print(len(state(tenant())["events"]), "events")
