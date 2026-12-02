#!/usr/bin/env python3
"""PostToolUse hook: format and lint-fix an edited .py/.pyi file with ruff.

Replaces ECC's node-based quality-gate hook. Silent no-op when ruff isn't
installed or the edited file isn't Python. Never blocks the edit.
"""
import json
import os
import shutil
import subprocess
import sys


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith((".py", ".pyi")) or not os.path.isfile(path):
        return

    ruff = shutil.which("ruff")
    cmd_prefix = [ruff] if ruff else None
    if cmd_prefix is None and shutil.which("uvx"):
        cmd_prefix = ["uvx", "--quiet", "ruff"]
    if cmd_prefix is None:
        return

    run = lambda *args: subprocess.run(
        [*cmd_prefix, *args, path], capture_output=True, text=True, timeout=25, check=False
    )
    try:
        run("check", "--fix", "--quiet", "--exit-zero")
        run("format", "--quiet")
        remaining = run("check", "--quiet", "--output-format=concise")
    except (subprocess.SubprocessError, OSError):
        return
    if remaining.returncode != 0 and remaining.stdout.strip():
        # Exit 2 on PostToolUse feeds stderr back to Claude so it can fix lint it introduced.
        print(f"ruff found issues it couldn't auto-fix in {path}:\n{remaining.stdout.strip()}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
