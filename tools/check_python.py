# SPDX-License-Identifier: AGPL-3.0-only
"""Check the full Git index from the repository root, without rewriting files."""

import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
from importlib.metadata import version

# The approved bootstrap and its generated copy share the package lock digest.
LOCKED = {"packaging/bootstrap/entry.py", "plugins/kapa/entry.py"}


def main():
    if version("ruff") != "0.14.10":
        raise SystemExit("Install ruff==0.14.10")
    raw = subprocess.check_output(["git", "ls-files", "-z", "--", "*.py", "*.pyi"])
    files = [os.fsdecode(name) for name in raw.split(b"\0") if name]
    for name in files:
        path = Path(name)
        if path.is_symlink() or not path.is_file():
            raise SystemExit(f"Expected tracked regular file: {name}")
    lock = json.loads(Path("packaging/packages.lock.json").read_bytes())
    digest = lock["packages"]["claude-code/kapa"]["files"]["entry.py"]
    for name in LOCKED:
        if (
            name not in files
            or hashlib.sha256(Path(name).read_bytes()).hexdigest() != digest
        ):
            raise SystemExit(f"Package digest mismatch: {name}")
    editable = [name for name in files if name not in LOCKED]
    if not editable:
        raise SystemExit("No editable Python files found")
    for args, paths in [(["check"], files), (["format", "--check"], editable)]:
        subprocess.run(
            [
                sys.executable,
                "-I",
                "-B",
                "-m",
                "ruff",
                *args,
                "--isolated",
                "--target-version",
                "py312",
                "--no-cache",
                "--",
                *paths,
            ],
            check=True,
        )


if __name__ == "__main__":
    main()
