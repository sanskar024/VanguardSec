# Build ledger
- [x] 0 Setup
- [x] 1 Telemetry
- [x] 2 Prevent
- [x] 3 Triage
- [x] 4 Correlation
- [x] 5 Approvals
- [x] 6 Verification
- [x] 7 Gateway
- [x] 8 Resilience
- [x] 9 Console
- [x] 10 Benchmarks
- [x] 11 Release

## 0 · Bootstrap local API
.gitignore, .python-version, README.md, app.py, docs/BUILD.md, docs/STATUS.md, pyproject.toml, tests/test_0.py, uv.lock

Smoke test initially failed on missing app. Pinned 3.11 after FAISS wheel mismatch. Dry run returns a finding without writes. Docker engine offline.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 1 passed in 0.99s. Next: 1.

## 1 · Store tenant-scoped synthetic telemetry
app.py, postgres.sql, schema.sql, store.py, tests/test_1.py

Fixed parameter handling differences between PostgreSQL and SQLite. uv run python store.py seeded 10 records in local PostgreSQL. SQLite API tests use deterministic data.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 2 passed in 0.90s. Next: 2.

## 2 · Evaluate preventive rules with OPA
app.py, policy.rego, prevent.py, tests/test_2.py

Missing module test then real OPA 1.4.2 CLI. Policy failure blocks requests. Scanner consumes normalized configuration.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 3 passed in 1.27s. Next: 3.

## 3 · Ground LangGraph triage in local evidence
tests/conftest.py, tests/test_3.py, triage.py

Started with missing triage module. Offline feature hashing avoids model downloads. Curated reference cards are illustrative, not live feeds.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 4 passed in 5.30s. Next: 4.

## 4 · Reconstruct bounded incident timelines
correlate.py, postgres.sql, schema.sql, tests/test_4.py

Four-stage chain is exact with noise present. Edges link ordered observations within 300 seconds. Cycles stop traversal.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 5 passed in 1.92s. Next: 5.

## 5 · Bind single-use reviews to revision and expiry
cure.py, postgres.sql, schema.sql, tests/test_5.py

Concurrent reviewers compete for one transactional state transition. Only session revocation is tier one. Race, expiry and parameter checks passed.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 6 passed in 2.05s. Next: 6.

## 6 · Verify and reverse simulated containment
correlate.py, tests/test_6.py, workflow.py

Changed timeline arrow for Windows console. uv run python workflow.py demonstrated blocked deployment, scripted reviewer approval and rollback. Replay checks simulated access conditions in one transaction.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 7 passed in 2.35s. Next: 7.

## 7 · Enforce gateway decisions before local execution
docs/Aegis.md, gateway.py, tests/test_7.py, workflow.py

FastAPI mock verified deny, pause and retry. No live gateway was available. Signed adapter contract documented in docs/Aegis.md.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 8 passed in 2.52s. Next: 8.

## 8 · Quarantine untrusted instructions and bound automatic responses
cure.py, postgres.sql, safety.py, schema.sql, tests/test_8.py, workflow.py

Poisoned data stays visible for review. Auto actions require exact synthetic records and a transactional five-minute budget. Tested 80 bait alerts.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 9 passed in 3.43s. Next: 9.

## 9 · Ship React incident desk and instrument reviews
.gitignore, app.py, console_api.py, desk.css, desk.spec.ts, desk.tsx, index.html, package-lock.json, package.json, playwright.config.ts, tests/test_9.py, tsconfig.json

Initial endpoint returned 404. npm exec tsc, npm exec vite build and npm exec playwright test passed in Chrome including approval, rollback and 375px width. Server-configured reviewer represents one local operator. Traces retained in memory.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 10 passed in 5.02s. Next: 10.

## 10 · Measure synthetic detection and transactional recovery
benchmark.py, docs/bench.json, docs/bench.md, tests/test_10.py

uv run python benchmark.py ran 60 tiny trials. Fixed Git revision capture before isolated environment changes. See docs/bench.md for synthetic results.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 11 passed in 3.91s. Next: 11.

## 11 · Release candidate
README.md, SECURITY.md, docs/demo.md, docs/bench.*, setup_opa.py, pg_probe.py, rehearse.py, .github/workflows/check.yml, store.py, cure.py, prevent.py, safety.py, workflow.py and tests/test_11.py.

A duplicate event could seed an unrelated resource. The release test failed before moving resource creation after the insert check. Fixed session and IP targeting. Local checks passed with uv run python rehearse.py (two installs, builds, 12 tests each and cleanup), uv run python pg_probe.py (PostgreSQL 17 with non-superuser), npm exec playwright test, uv pip check, npm audit --omit=dev and uv run python benchmark.py. OPA setup verifies the download digest. Live Aegis and WSL2 have not been exercised. See GitHub Actions for the remote Linux result.
