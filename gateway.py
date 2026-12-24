import hmac
import os
from typing import Protocol
from urllib.parse import urlparse

import httpx
from fastapi import FastAPI, HTTPException, Request

from cure import digest, get, require, validate
from store import db, tenant


class Executor(Protocol):
    def run(self, key: str) -> dict: ...


class LocalSandboxExecutor:
    def run(self, key):
        from workflow import execute

        return execute(key)


def signature(secret, data):
    return hmac.digest(secret, digest(data).encode(), "sha256").hex()


class AegisGatewayExecutor:
    def __init__(self, client, secret):
        self.client = client
        self.secret = secret

    def run(self, key):
        with db() as q:
            p = get(q, key)
            if p["status"] == "verified":
                return p
            require(p["status"] == "approved")
            validate(p)
        args = {
            "target": p["target"],
            "revision": p["revision"],
            "binding": p["digest"],
        }
        body = {
            "tenant": tenant(),
            "agent": "vanguard",
            "tool": p["playbook"],
            "arguments": args,
            "digest": digest(args),
            "operation": key,
            "expires": p["expiry"],
        }
        headers = {"Idempotency-Key": key, "X-Signature": signature(self.secret, body)}
        if os.getenv("AEGIS_TOKEN"):
            headers["Authorization"] = "Bearer " + os.environ["AEGIS_TOKEN"]
        response = self.client.post("/v1/invocations", json=body, headers=headers)
        response.raise_for_status()
        decision = response.json()
        if decision["status"] == "approval_required":
            response = self.client.get("/v1/invocations/" + key, headers=headers)
            response.raise_for_status()
            decision = response.json()
        require(decision["operation"] == key and decision["binding"] == p["digest"])
        if decision["status"] != "allowed":
            return {
                "status": "approval_required"
                if decision["status"] == "approval_required"
                else "denied"
            }
        return LocalSandboxExecutor().run(key)


def dispatch(key):
    url = os.getenv("AEGIS_URL")
    if not url:
        return LocalSandboxExecutor().run(key)
    require(
        urlparse(url).hostname in ("127.0.0.1", "localhost", "::1")
        and bool(os.getenv("AEGIS_SECRET"))
    )
    with httpx.Client(base_url=url, timeout=3, trust_env=False) as client:
        return AegisGatewayExecutor(client, os.environ["AEGIS_SECRET"].encode()).run(
            key
        )


def mock(secret, mode="approval_required"):
    api = FastAPI()
    ledger = {}

    @api.post("/v1/invocations")
    async def invoke(request: Request):
        data = await request.json()
        key = request.headers["Idempotency-Key"]
        if (
            not hmac.compare_digest(
                request.headers["X-Signature"], signature(secret, data)
            )
            or key != data["operation"]
        ):
            raise HTTPException(403)
        return ledger.setdefault(
            key,
            {"operation": key, "binding": data["arguments"]["binding"], "status": mode},
        )

    @api.get("/v1/invocations/{key}")
    def poll(key: str):
        return ledger[key]

    return api


def server():
    return mock(os.environ["AEGIS_SECRET"].encode())
