# Five-minute demo
Start with a fresh seeded desk and API docs in two tabs.

**0:00–1:00** Submit POST /v1/prevent/gate with `{"permissions":["iam:*"]}` and compare it with `{"permissions":["iam:GetRole"]}`. Point out IAM01 and the digest.

**1:00–2:30** Select incident 42-0. Open the role grant event and trace the login burst, simulated session loss, role grant and storage read. Inspect 42-7 as an independent transfer alert. The different identity keeps it outside the first chain.

**2:30–3:30** Review the before and after state, approve the key change, inspect reviewer history and roll back. Verify the restored state at GET /v1/state/demo.

**3:30–4:15** Open 42-8. Tool text triggers a safety hold. Run `uv run python -m pytest tests/test_8.py -q` to show the admin bait scenario.

**4:15–5:00** Run `uv run python workflow.py` to show verification success and automatic rollback. Show docs/bench.md and explain the synthetic workload.
