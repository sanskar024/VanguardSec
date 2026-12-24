from fastapi import FastAPI

app = FastAPI(title="VanguardSec")


@app.post("/smoke")
def smoke(event: dict):
    return {
        "incident": "wildcard"
        if event.get("kind") == "iam" and event.get("action") == "iam:*"
        else None,
        "mutated": False,
    }
