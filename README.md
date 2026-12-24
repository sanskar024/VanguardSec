# VanguardSec
PowerShell or WSL2 with uv: run `uv sync --locked`, then `uv run uvicorn app:app --host 127.0.0.1`. Open http://127.0.0.1:8000/docs and try POST /smoke with {"kind":"iam","action":"iam:*"}. Run `uv run python -m pytest`. Stop with Ctrl+C.
