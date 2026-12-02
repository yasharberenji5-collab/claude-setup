#!/usr/bin/env python3
"""PostToolUse hook: format and lint-fix an edited .py/.pyi file with ruff.

Opt-in per project: it only runs when the file's project has a ruff config
(ruff.toml, .ruff.toml, or a pyproject.toml with a [tool.ruff] section), so it
never restyles existing code that doesn't use ruff. Silent no-op otherwise, or
when ruff isn't installed. Never blocks the edit.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path


def has_ruff_config(file_path: str) -> bool:
    """True if a folder above the file (up to the home folder or a git root) configures ruff."""
    home = Path.home().resolve()
    for folder in Path(file_path).resolve().parents:
        if (folder / "ruff.toml").is_file() or (folder / ".ruff.toml").is_file():
            return True
        pyproject = folder / "pyproject.toml"
        if pyproject.is_file():
            try:
                if "[tool.ruff" in pyproject.read_text(encoding="utf-8", errors="ignore"):
                    return True
            except OSError:
                pass
        if folder == home or (folder / ".git").exists():
            return False
    return False


def main() -> None:
    try:
        data = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        return
    path = (data.get("tool_input") or {}).get("file_path") or ""
    if not path.endswith((".py", ".pyi")) or not os.path.isfile(path):
        return
    if not has_ruff_config(path):
        return

    ruff = shutil.which("ruff")
    cmd_prefix = [ruff] if ruff else None
    if cmd_prefix is None and shutil.which("uvx"):
        cmd_prefix = ["uvx", "--quiet", "ruff"]
    if cmd_prefix is None:
        return

    def run(*args: str) -> subprocess.CompletedProcess:
        return subprocess.run(
            [*cmd_prefix, *args, path],
            capture_output=True,
            text=True,
            timeout=25,
            check=False,
        )

    try:
        run("check", "--fix", "--quiet", "--exit-zero")
        run("format", "--quiet")
        remaining = run("check", "--quiet", "--output-format=concise")
    except (subprocess.SubprocessError, OSError):
        return
    if remaining.returncode != 0 and remaining.stdout.strip():
        # Exit 2 on PostToolUse feeds stderr back to Claude so it can fix lint it introduced.
        print(
            f"ruff found issues it couldn't auto-fix in {path}:\n{remaining.stdout.strip()}",
            file=sys.stderr,
        )
        sys.exit(2)


if __name__ == "__main__":
    main()
