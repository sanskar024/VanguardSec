import os
import time
from typing import Literal

from fastapi import APIRouter, Header, HTTPException, Response
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import SimpleSpanProcessor
from opentelemetry.sdk.trace.export.in_memory_span_exporter import InMemorySpanExporter
from prometheus_client import Gauge, Histogram, generate_latest

from correlate import detect
from cure import approve, plan, plans
from gateway import dispatch
from safety import safe
from store import check, generate, state
from workflow import rollback

router = APIRouter()
provider = TracerProvider()


class Ring(InMemorySpanExporter):
    def export(self, spans):
        if len(self.get_finished_spans()) >= 128:
            self.clear()
        return super().export(spans)


provider.add_span_processor(SimpleSpanProcessor(Ring()))
trace = provider.get_tracer("lab")
latency = Histogram("triage_seconds", "Investigation latency")
duration = Histogram("remediation_seconds", "Review and execution time")
precision = Gauge("detection_precision", "Seed 42 precision")
fpr = Gauge("false_positive_rate", "Seed 42 false positive rate")


def actor():
    return os.getenv("LAB_REVIEWER", "local-analyst")


@router.get("/metrics")
def metrics():
    return Response(generate_latest(), media_type="text/plain")


@router.get("/v1/console/{scope}")
def console(scope: str):
    with trace.start_as_current_span("investigate"), latency.time():
        rows = state(scope)["events"]
        ctx = detect.invoke({"events": rows})
        plan(ctx)
        known = {r["id"] for r in generate() if r in rows}
        predicted = {a["id"] for a in ctx["alerts"]} & known
        negative = {"42-1", "42-4"} & known
        precision.set(len(predicted - negative) / max(1, len(predicted)))
        fpr.set(len(predicted & negative) / max(1, len(negative)))
        for chain in ctx["chains"]:
            chain["hold"] = not safe(chain["timeline"])
        return {
            "chains": ctx["chains"],
            "plans": plans(),
            "actor": actor(),
            "at": time.time(),
        }


@router.post("/v1/review/{scope}/{key}/{decision}")
def review(
    scope: str,
    key: str,
    decision: Literal["approve", "reject", "rollback", "retry"],
    x_lab: str = Header(),
):
    check(scope)
    if x_lab != "console":
        raise HTTPException(403)
    with trace.start_as_current_span("review"), duration.time():
        if decision == "rollback":
            return rollback(key, actor())
        if decision == "reject":
            return approve(key, actor(), True)
        if decision == "approve":
            approve(key, actor())
        return dispatch(key)
