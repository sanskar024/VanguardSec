from store import db, tenant
from triage import classify, pipeline

order = ["login_burst", "session_loss", "role_grant", "bucket_read", "export_spike"]
links = ["triggered_by", "escalated_to", "accessed", "exfiltrated_from"]


def walk(edges, start, depth=6):
    path = []
    while start and start not in path and len(path) < depth:
        path.append(start)
        start = edges.get(start)
    return path


def correlate(ctx):
    alerts = {a["id"]: a for a in ctx["alerts"]}
    rows = {e["id"]: e for e in ctx["events"] if e["id"] in alerts}
    edges = {}
    labels = {}
    for e in sorted(rows.values(), key=lambda x: x["at"]):
        if e["action"] not in order[1:]:
            continue
        i = order.index(e["action"]) - 1
        candidates = [
            p
            for p in rows.values()
            if p["action"] == order[i]
            and 0 < e["at"] - p["at"] <= 300
            and p["id"] not in edges
            and p["principal"] == e["principal"]
            and (p["ip"] == e["ip"] or p["session"] == e["session"])
            and (i != 3 or e["resource"] == p["resource"])
        ]
        if candidates:
            p = max(candidates, key=lambda x: x["at"])
            edges[p["id"]] = e["id"]
            labels[p["id"]] = links[i]
    chains = []
    with db() as q:
        for src, dst in edges.items():
            q(
                "INSERT INTO edges VALUES(?,?,?,?) ON CONFLICT DO NOTHING",
                tenant(),
                src,
                dst,
                labels[src],
            )
        for root in rows:
            if root in edges.values():
                continue
            ids = walk(edges, root)
            timeline = [
                {
                    **rows[i],
                    "techniques": alerts[i]["techniques"],
                    "link": labels.get(i),
                    "severity": alerts[i]["severity"],
                }
                for i in ids
            ]
            chains.append(
                {
                    "id": root,
                    "timeline": timeline,
                    "identities": sorted({r["principal"] for r in timeline}),
                    "services": sorted({r["resource"] for r in timeline}),
                    "summary": " -> ".join(
                        f"{r['at']}s {r['action']}" for r in timeline
                    ),
                }
            )
    return {"chains": chains}


detect = pipeline(classify, correlate)
