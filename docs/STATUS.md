# Build ledger
- [x] 0 Setup
- [ ] 1 Telemetry
- [ ] 2 Prevent
- [ ] 3 Triage
- [ ] 4 Correlation
- [ ] 5 Approvals
- [ ] 6 Verification
- [ ] 7 Gateway
- [ ] 8 Resilience
- [ ] 9 Console
- [ ] 10 Benchmarks
- [ ] 11 Release

## 0 · Bootstrap local API
.gitignore, .python-version, README.md, app.py, docs/BUILD.md, docs/STATUS.md, pyproject.toml, tests/test_0.py, uv.lock

Smoke test initially failed on missing app. Pinned 3.11 after FAISS wheel mismatch. Dry run returns a finding without writes. Docker engine offline.

uv run ruff format . / ruff check --fix . / uv run python -m pytest -q — 1 passed in 0.99s. Next: 1.
