# Engineering contract
Build a local synthetic SOC on Windows or WSL2 with an 8 GB budget. Run one API worker on loopback. Keep database and policy profiles separate. Only generated data belongs here. No real cloud access, arbitrary commands or model-driven writes.
 
FastAPI validates telemetry. LangGraph coordinates retrieval and evidence analysis. Only an executor can change sandbox state after policy and approval checks. Fail closed on bad evidence, stale decisions and timeouts. Record failures and recovery in STATUS. Start each phase with a failing test and run the cumulative suite before pushing.

## Decision 1
Use deterministic offline decisions and synthetic fixtures so an incident can be replayed without paid keys. This sacrifices open-ended language understanding for reproducibility.
