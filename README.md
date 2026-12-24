# VanguardSec

Inspect synthetic incidents, follow cited events and approve reversible changes in a local sandbox. All activity is simulated. Run one worker on loopback with a single trusted operator.

## Quickstart

Install uv, Node 24 or newer, Git and Chrome. Run these commands from the repository in Windows PowerShell or Ubuntu WSL2 on x86-64. The first install downloads locked dependencies and a checksum-verified OPA 1.4.2 binary. SQLite is the lightweight default.

```sh
uv sync --locked
uv run python setup_opa.py
uv run python workflow.py
npm ci
npm exec tsc
npm exec vite build
uv run python store.py
uv run uvicorn app:app --host 127.0.0.1 --port 8000
```

Open [Incident desk](http://127.0.0.1:8000/) or [API docs](http://127.0.0.1:8000/docs). Seed 42 creates ten observations. The feed refreshes every five seconds. The demo command uses its own temporary database, so it leaves the desk ready for review.

```text
block 100s login_burst -> 122s session_loss -> 131s role_grant -> 151s bucket_read
Untrusted tool evidence: held for manual review
disable_iam_key verified
tighten_bucket_acl rolled_back
```

Stop with Ctrl+C. To keep a previous run intact, choose a fresh LAB_DB filename before seeding and starting the server. To clean up, remove only the generated lab.db from this clone after shutdown if you no longer need that demo history. The CLI demo and clean rehearsals remove their own temporary folders.

## Architecture

```mermaid
flowchart LR
  A[Synthetic events] --> B[FastAPI and tenant store]
  B --> C[LangGraph]
  D[Normalized configuration] --> E[OPA]
  E --> C
  C --> F[BM25 and FAISS triage]
  F --> G[Evidence chains]
  G --> H[Allowlisted planner]
  H --> I[Reviewer or bounded auto policy]
  I --> J[Local executor]
  I --> K[Optional Aegis check]
  K --> J
  J --> L{Sandbox check}
  L -->|Pass| M[Verified]
  L -->|Fail| N[Restore snapshot]
  B --> O[React desk]
  O --> I
```

The gate evaluates normalized JSON and returns a decision, policy digest and hint. A blocked configuration never deploys. Historical event investigation continues independently. Text stays in the evidence record. Only structured signal names select local reference cards. Database event IDs must support the chosen technique. Edges require a shared identity, IP or session match and a bounded time gap. Traversal stops at cycles or six observations.

Use the desk to approve or reject a pending proposal. A verified change can be rolled back only if the revision and post-state still match. A failed check restores the snapshot inside the transaction. A worker failure before commit leaves the approved plan available for retry. If a plan expires after 15 minutes, review fresh evidence in a new lab run.

## Configuration and checks

Set environment variables in PowerShell with `$env:LAB_REVIEWER="Morgan"` or Bash with `export LAB_REVIEWER=Morgan`. LAB_TENANT defaults to demo. For another tenant, add `?tenant=NAME` to the console URL. Use separate server processes per tenant. For PostgreSQL 17 set LAB_DB to a disposable postgresql:// connection string for a non-superuser database owner. Supply credentials via local environment only. Run `uv run python pg_probe.py` to exercise row security, event immutability and rollback. This creates isolated test tenants in that database. The API runs idempotent schema setup from schema.sql and postgres.sql.

```sh
uv run ruff check .
uv run ruff format --check .
uv run python -m pytest -q
npm exec playwright test
uv run python benchmark.py
uv run python rehearse.py
```

Run heavy checks separately on an 8 GB laptop. The browser test starts a seeded local server on port 8139. Rehearsal copies tracked paths to two temporary folders and repeats installation, type checking, build, seed, demo, tests and cleanup. A working internet connection is required for setup. Tests use local inputs.

See [benchmark results](docs/bench.md), [JSON](docs/bench.json), [five-minute walkthrough](docs/demo.md), [gateway setup](docs/Aegis.md), [phase evidence](docs/STATUS.md), [engineering decisions](docs/BUILD.md) and [security limitations](SECURITY.md).

## Benchmark interpretation

Six seeds each run ten fixed scenario templates with timestamp variation. Recall and false positives are per trial. Citation accuracy checks stored event IDs and labels. Timings are local processing times including scripted approval. The benchmark simulates a worker exception after a write. It does not kill the OS process. The six benign trials each contain 32 repeated health checks. Results cannot estimate performance on real incidents.

## Interview questions

1. Why does the executor compare both the stored revision and snapshot inside a transaction?
2. Why can an event with a correct technique label still fail the evidence check?
3. What changes if a gateway response arrives after the approval expires?

## Portfolio statements

- Built a synthetic SOC demo and measured zero unauthorized sandbox mutations across 60 deterministic trials.
- Tested reversible remediation with six successful recoveries after injected worker exceptions and six successful failed-verification rollbacks.
