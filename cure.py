import hashlib
import json
import os
import time

from fastapi import HTTPException

from store import Action, db, tenant
from triage import pipeline

books = {
    "revoke_session_token": "session_revoked",
    "block_source_ip": "ip_blocked",
    "quarantine_container": "isolated",
    "disable_iam_key": "key_disabled",
    "tighten_bucket_acl": "private",
    "revert_config_patch": "restored",
}
mapping = {
    "session_loss": "revoke_session_token",
    "role_grant": "disable_iam_key",
    "bucket_read": "disable_iam_key",
    "public_bucket": "tighten_bucket_acl",
    "unknown_image": "quarantine_container",
    "export_spike": "block_source_ip",
}


def require(ok):
    if not ok:
        raise HTTPException(409, "Stale or invalid decision")


def digest(obj):
    return hashlib.sha256(
        json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def stamp(p):
    return digest(
        {
            k: p[k]
            for k in [
                "tenant",
                "incident",
                "playbook",
                "target",
                "revision",
                "expiry",
                "before",
                "after",
                "tier",
                "id",
            ]
        }
    )


def validate(p, now=None):
    require(
        p["tenant"] == tenant()
        and p["playbook"] in books
        and p["digest"] == stamp(p)
        and (time.time() if now is None else now) < p["expiry"]
    )


def locked(sql):
    return sql + (
        " FOR UPDATE" if os.getenv("LAB_DB", "").startswith("postgresql://") else ""
    )


def resource(q, target):
    row = q(
        locked("SELECT rev,body FROM resources WHERE tenant=? AND id=?"),
        tenant(),
        target,
    ).fetchone()
    require(row)
    return row[0], json.loads(row[1])


def get(q, key):
    row = q(
        locked("SELECT body FROM plans WHERE tenant=? AND id=?"), tenant(), key
    ).fetchone()
    require(row)
    return json.loads(row[0])


def save(q, p, status, actor="system"):
    p["status"] = status
    p["history"].append({"at": time.time(), "actor": actor, "status": status})
    q(
        "INSERT INTO plans VALUES(?,?,?) ON CONFLICT(tenant,id) DO UPDATE SET body=excluded.body",
        tenant(),
        p["id"],
        json.dumps(p),
    )
    return p


def plans():
    with db() as q:
        return [
            json.loads(r[0])
            for r in q("SELECT body FROM plans WHERE tenant=?", tenant())
        ]


def propose(incident, book, target):
    require(book in books)
    key = digest([tenant(), incident, book, target])[:24]
    with db() as q:
        rev, before = resource(q, target)
        if q("SELECT 1 FROM plans WHERE tenant=? AND id=?", tenant(), key).fetchone():
            return get(q, key)
        p = Action(
            id=key, tenant=tenant(), incident=incident, target=target, playbook=book
        ).model_dump()
        p.update(
            history=[],
            tier=1 if book == "revoke_session_token" else 2,
            revision=rev,
            before=before,
            after={**before, books[book]: True},
            expiry=int(time.time()) + 900,
        )
        p["digest"] = stamp(p)
        save(q, p, "proposed")
        return save(q, p, "pending_approval")


def approve(key, reviewer, reject=False):
    with db() as q:
        p = get(q, key)
        require(
            p["status"] == "pending_approval"
            and reviewer
            and (reviewer != "auto" or p["tier"] == 1)
        )
        validate(p)
        require(resource(q, p["target"]) == (p["revision"], p["before"]))
        return save(q, p, "rejected" if reject else "approved", reviewer)


def plan(ctx):
    from safety import safe

    out = []
    for chain in ctx["chains"]:
        last = chain["timeline"][-1]
        a = last["action"]
        if a in mapping and safe(chain["timeline"]):
            target = last[
                {
                    "bucket_read": "principal",
                    "role_grant": "principal",
                    "export_spike": "ip",
                    "session_loss": "session",
                }.get(a, "resource")
            ]
            out.append(propose(chain["id"], mapping[a], target))
    return {"plans": out}


planner = pipeline(plan)
