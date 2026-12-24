import hashlib
import json
import os
import subprocess
from pathlib import Path

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from store import Id

router = APIRouter()


class Config(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    permissions: list[str] = Field(default_factory=list, max_length=100)
    public: bool = False
    encrypted: bool = True
    registry: str = "lab.local"
    tool_args: dict[Id, str] = {}
    text: str = Field(default="", max_length=2048)


hints = {
    "IAM01": "List specific permissions",
    "STO01": "Restrict public access",
    "VOL01": "Enable encryption",
    "IMG01": "Use lab.local",
    "MCP01": "Pass only the reports resource",
    "TEXT": "Review untrusted data",
    "OK": "No change required",
    "OFFLINE": "Restore policy service",
}


@router.post("/v1/prevent/scan")
@router.post("/v1/prevent/gate")
def gate(config: Config):
    path = Path("policy.rego")
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    data = config.model_dump(exclude={"text"})
    data["untrusted"] = {"text": "".join(c for c in config.text if c.isprintable())}
    try:
        binary = os.getenv("OPA_BIN") or (
            ".local/opa.exe"
            if Path(".local/opa.exe").exists()
            else ".local/opa"
            if Path(".local/opa").exists()
            else "opa"
        )
        result = subprocess.run(
            [
                binary,
                "eval",
                "-I",
                "-f",
                "raw",
                "-d",
                str(path),
                "data.vanguard.violations",
            ],
            input=json.dumps(data),
            capture_output=True,
            text=True,
            timeout=3,
            check=True,
        )
        rules = sorted(json.loads(result.stdout))
    except (OSError, subprocess.SubprocessError, ValueError, TypeError):
        rules = ["OFFLINE"]
    rule = rules[0] if rules else "TEXT" if config.text else "OK"
    return {
        "decision": "block" if rules else "escalate" if config.text else "allow",
        "rule": rule,
        "violations": rules,
        "digest": digest,
        "hint": hints[rule],
    }
