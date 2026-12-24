import json
import os
import time

from fastapi import HTTPException
from prometheus_client import Counter

from store import generate, tenant

trips = Counter("circuit_breaker_trips", "Refused containment attempts")


def safe(rows):
    return bool(rows) and all(
        not e["text"]
        and not any(
            k in s.lower()
            for s in [e["principal"], e["resource"]]
            for k in ["admin", "root", "system", "breakglass"]
        )
        for e in rows
    )


def limit(identities, services):
    if len(identities) > 3 or len(services) > 2:
        trips.inc()
        raise HTTPException(429, "Containment budget exhausted")


def authorize(q, p):
    if os.getenv("LAB_DB", "").startswith("postgresql://"):
        q("SELECT pg_advisory_xact_lock(hashtext(?))", tenant())
    row = q(
        "SELECT body FROM events WHERE tenant=? AND id=?", tenant(), p["incident"]
    ).fetchone()
    if not row or not safe([json.loads(row[0])]):
        raise HTTPException(409, "Manual investigation required")
    if p["history"][-1]["actor"] != "auto":
        return
    event = json.loads(row[0])
    if (
        event not in generate()
        or event["principal"] != p["target"]
        or event["action"] != "session_loss"
    ):
        raise HTTPException(409, "Unconfirmed signal")
    now = time.time()
    used = q(
        "SELECT identity_id,service FROM budget WHERE tenant=? AND at>?",
        tenant(),
        now - 300,
    ).fetchall()
    if len(used) >= 10:
        trips.inc()
        raise HTTPException(429, "Rate limit")
    limit(
        {x[0] for x in used} | {event["principal"]},
        {x[1] for x in used} | {event["resource"]},
    )
    q(
        "INSERT INTO budget VALUES(?,?,?,?)",
        tenant(),
        now,
        event["principal"],
        event["resource"],
    )
