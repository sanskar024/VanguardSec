import hashlib
from typing import Literal, TypedDict

import faiss
import numpy as np
from langgraph.graph import END, START, StateGraph
from rank_bm25 import BM25Okapi

from store import Finding, Id, state, tenant

faiss.omp_set_num_threads(1)
cards = {
    "login_burst": ("T1110.004", "Review failed sign-ins and rate limits"),
    "session_loss": ("T1539", "Inspect session reuse across clients"),
    "role_grant": ("T1098.003", "Compare cloud role changes to approved access"),
    "bucket_read": ("T1530", "Check sensitive storage access"),
    "public_bucket": ("T1530", "Review bucket exposure"),
    "export_spike": ("T1567", "Inspect outbound transfer volume"),
    "untrusted_output": ("AML.T0051.001", "OWASP LLM01 isolate untrusted tool output"),
    "unknown_image": ("T1610", "Verify image provenance"),
    "log4j_review": (
        "CVE-2021-44228",
        "Review affected Log4j inventory and patch status",
    ),
}
keys = list(cards)


def terms(k):
    return [k, *k.split("_"), *cards[k][1].lower().split()]


def embedding(words):
    v = np.zeros(256, dtype="float32")
    for word in words:
        v[hashlib.sha256(word.encode()).digest()[0]] += 1
    return v / np.linalg.norm(v)


corpus = [terms(k) for k in keys]
bm = BM25Okapi(corpus)
index = faiss.IndexFlatIP(256)
index.add(np.stack([embedding(words) for words in corpus]))


def retrieve(action):
    words = [action, *action.split("_")]
    sims, idx = index.search(embedding(words)[None, :], len(keys))
    scores = bm.get_scores(words)
    scores[idx[0]] += sims[0]
    return keys[int(scores.argmax())]


class IncidentTriage(Finding):
    severity: Literal["high", "medium"]
    confidence: float
    techniques: list[Id]
    guidance: str


class Context(TypedDict, total=False):
    events: list[dict]
    alerts: list[dict]
    chains: list[dict]
    plans: list[dict]
    prevention: dict
    results: list[dict]
    approved: list[str]


def grounded(alert, records=None):
    records = state(tenant())["events"] if records is None else records
    return (
        alert["tenant"] == tenant()
        and bool(alert["events"])
        and alert["rule"] in cards
        and alert["techniques"] == [cards[alert["rule"]][0]]
        and all(
            any(e["id"] == i and e["action"] == alert["rule"] for e in records)
            for i in alert["events"]
        )
    )


def classify(ctx):
    records = state(tenant())["events"]
    hits = []
    for e in ctx["events"]:
        a = e["action"]
        if a not in cards or e not in records:
            continue
        k = retrieve(a)
        tag, hint = cards[k]
        h = IncidentTriage(
            id=e["id"],
            tenant=tenant(),
            rule=k,
            events=[e["id"]],
            severity="medium" if a in ["unknown_image", "login_burst"] else "high",
            confidence=0.95,
            techniques=[tag],
            guidance=hint,
        ).model_dump()
        if grounded(h, records):
            hits.append(h)
    return {"alerts": hits}


def pipeline(*steps):
    graph = StateGraph(Context)
    last = START
    for step in steps:
        graph.add_node(step.__name__, step)
        graph.add_edge(last, step.__name__)
        last = step.__name__
    graph.add_edge(last, END)
    return graph.compile()


triage = pipeline(classify)
