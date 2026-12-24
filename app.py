from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from console_api import router as console_router
from prevent import router as prevent_router
from store import migrate, router

app = FastAPI(title="VanguardSec")


@app.post("/smoke")
def smoke(event: dict):
    return {
        "incident": "wildcard"
        if event.get("kind") == "iam" and event.get("action") == "iam:*"
        else None,
        "mutated": False,
    }


app.include_router(router)
migrate()

app.include_router(prevent_router)

app.include_router(console_router)
if Path("dist").exists():
    app.mount("/", StaticFiles(directory="dist", html=True))
