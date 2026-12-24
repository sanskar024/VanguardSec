from fastapi import FastAPI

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
