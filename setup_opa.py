import hashlib
import os
from pathlib import Path

import httpx

windows = os.name == "nt"
name = "opa_windows_amd64.exe" if windows else "opa_linux_amd64_static"
target = Path(".local") / ("opa.exe" if windows else "opa")
expected = (
    "9c047d572dceebaf54c540c16ddf8c811504b9d511b6ce00287ae8933508aa56"
    if windows
    else "2c0ccdbbe0b8e2a5d12d9c42d92f1f34f494ffb32d1f3c4ddc36101be637d66f"
)


def install():
    target.parent.mkdir(exist_ok=True)
    if target.exists() and hashlib.sha256(target.read_bytes()).hexdigest() == expected:
        return
    with httpx.stream(
        "GET",
        "https://openpolicyagent.org/downloads/v1.4.2/" + name,
        follow_redirects=True,
        timeout=60,
    ) as response:
        response.raise_for_status()
        checksum = hashlib.sha256()
        temp = target.with_suffix(".part")
        with temp.open("wb") as f:
            for chunk in response.iter_bytes():
                checksum.update(chunk)
                f.write(chunk)
        if checksum.hexdigest() != expected:
            raise ValueError("OPA download mismatch")
        temp.chmod(0o755)
        temp.replace(target)


if __name__ == "__main__":
    install()
