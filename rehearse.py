"""Run two independent installs from the Git index."""

import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def run():
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    files = subprocess.check_output(["git", "ls-files", "-z"]).decode().split("\0")
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith(("LAB_", "AEGIS_", "GIT_CONFIG_"))
        and k not in ["VIRTUAL_ENV", "OPA_BIN"]
    }
    env["LAB_REVISION"] = "clean-copy"
    for trial in range(2):
        with tempfile.TemporaryDirectory() as folder:
            for name in filter(None, files):
                target = Path(folder) / name
                target.parent.mkdir(exist_ok=True, parents=True)
                shutil.copyfile(name, target)
            for command in [
                ["uv", "sync", "--locked"],
                ["uv", "run", "python", "setup_opa.py"],
                ["uv", "pip", "check"],
                [npm, "ci", "--no-audit"],
                [npm, "exec", "tsc"],
                [npm, "exec", "vite", "build"],
                ["uv", "run", "python", "store.py"],
                ["uv", "run", "python", "workflow.py"],
                ["uv", "run", "python", "-m", "pytest", "-q"],
            ]:
                subprocess.run(command, cwd=folder, env=env, check=True, timeout=180)
        assert not Path(folder).exists()
        print("Clean install and cleanup passed", trial + 1, flush=True)


if __name__ == "__main__":
    run()
