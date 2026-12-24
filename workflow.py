import json
import os
import tempfile
from pathlib import Path

from correlate import correlate, detect
from cure import approve, get, plan, require, resource, save, validate
from gateway import dispatch
from prevent import Config, gate
from store import Event, db, generate, ingest, migrate, state, tenant
from triage import classify, pipeline


def exposed(playbook, config):
    return not {
        "revoke_session_token": config.get("session_revoked"),
        "disable_iam_key": config.get("key_disabled"),
        "tighten_bucket_acl": config.get("private"),
        "block_source_ip": config.get("ip_blocked"),
        "quarantine_container": config.get("isolated"),
        "revert_config_patch": config.get("restored"),
    }[playbook]


def write(q, p, revision, body):
    require(
        q(
            "UPDATE resources SET rev=rev+1,body=? WHERE tenant=? AND id=? AND rev=?",
            json.dumps(body),
            tenant(),
            p["target"],
            revision,
        ).rowcount
        == 1
    )


def execute(key, fail=False, crash=False):
    with db() as q:
        p = get(q, key)
        require(p["status"] == "approved")
        validate(p)
        rev, before = resource(q, p["target"])
        require(
            (rev, before) == (p["revision"], p["before"])
            and exposed(p["playbook"], before)
        )
        from safety import authorize

        authorize(q, p)
        save(q, p, "executing")
        write(q, p, rev, p["after"])
        if crash:
            raise RuntimeError("Injected worker failure")
        current = resource(q, p["target"])[1]
        if fail or exposed(p["playbook"], current):
            write(q, p, rev + 1, before)
            return save(q, p, "rolled_back")
        return save(q, p, "verified")


def rollback(key, reviewer):
    with db() as q:
        p = get(q, key)
        require(
            p["status"] == "verified"
            and resource(q, p["target"]) == (p["revision"] + 1, p["after"])
        )
        write(q, p, p["revision"] + 1, p["before"])
        return save(q, p, "rolled_back", reviewer)


def collect(ctx):
    for e in ctx["events"]:
        ingest(Event(**e))
    return {"events": state(tenant())["events"]}


def prevent(ctx):
    return {"prevention": gate(Config(**ctx.get("prevention", {})))}


def respond(ctx):
    results = []
    for p in ctx["plans"]:
        if p["status"] == "pending_approval" and p["tier"] == 1:
            approve(p["id"], "auto")
        elif p["status"] != "approved":
            continue
        results.append(dispatch(p["id"]))
    return {"results": results}


workflow = pipeline(collect, prevent, classify, correlate, plan, respond)


def demo():
    migrate()
    ctx = workflow.invoke(
        {"events": generate(), "prevention": {"permissions": ["iam:*"]}}
    )
    results = []
    for p in ctx["plans"]:
        if p["incident"] in ["42-0", "42-6"]:
            approve(p["id"], "demo-reviewer")
            results.append(execute(p["id"], fail=p["incident"] == "42-6"))
    return {
        "prevention": ctx["prevention"],
        "timeline": ctx["chains"][0]["summary"],
        "results": results,
    }


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        os.environ["LAB_DB"] = str(Path(d) / "demo.db")
        result = demo()
        print(result["prevention"]["decision"], result["timeline"])
        print(
            "Untrusted tool evidence: held for manual review"
            if not any(
                p["incident"] == "42-8"
                for p in plan(detect.invoke({"events": state(tenant())["events"]}))[
                    "plans"
                ]
            )
            else "Unexpected proposal"
        )
        for p in result["results"]:
            print(p["playbook"], p["status"])
