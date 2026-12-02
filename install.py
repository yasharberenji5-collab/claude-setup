#!/usr/bin/env python3
"""Install the Python-focused ECC subset into your Claude Code config.

    python3 install.py            # install into ~/.claude (all projects)
    python3 install.py --project  # install into ./.claude (this repo only)
    python3 install.py --no-creative  # skip the video/drawing skills
    python3 install.py --auto-update  # also pull this repo and reinstall at each session start
    python3 install.py --uninstall [--project]

Existing files with the same name are backed up to <target>/.ecc-backup-<time>/
before being replaced. Works on macOS, Linux and Windows.
"""

import argparse
import json
import os
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent / "claude"
MANIFEST = ".ecc-python-manifest.json"
HOOK_MARK = "ecc-python/ruff-format"


def target_dir(project: bool) -> Path:
    if project:
        return Path.cwd() / ".claude"
    env = os.environ.get("CLAUDE_CONFIG_DIR", "").strip()
    return Path(env).expanduser() if env else Path.home() / ".claude"


def hook_entry(target: Path) -> dict:
    script = target / "hooks" / "ecc-python" / "ruff-format.py"
    py = "python" if os.name == "nt" else "python3"
    return {
        "matcher": "Edit|Write|MultiEdit",
        "hooks": [{"type": "command", "command": f'{py} "{script}"', "timeout": 30}],
    }


UPDATE_MARK = "claude-setup/update.sh"


def update_entry() -> dict:
    script = Path(__file__).resolve().parent / "update.sh"
    return {
        "hooks": [{"type": "command", "command": f'bash "{script}"', "timeout": 60}]
    }


def strip_hook(settings: dict) -> None:
    """Remove our hook entries (ruff formatter, auto-update) and leave everything else."""
    hooks = settings.get("hooks", {})
    for event, mark in (("PostToolUse", HOOK_MARK), ("SessionStart", UPDATE_MARK)):
        entries = hooks.get(event)
        if not entries:
            continue
        kept = [
            h
            for h in entries
            if not any(
                mark in x.get("command", "").replace("\\", "/")
                for x in h.get("hooks", [])
            )
        ]
        if kept:
            hooks[event] = kept
        else:
            del hooks[event]
    if "hooks" in settings and not settings["hooks"]:
        del settings["hooks"]


def load_settings(path: Path) -> dict:
    if not path.exists():
        return {}
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        sys.exit(f"{path} isn't valid JSON; fix it first, nothing was changed.")


def remove_ours(target: Path) -> list:
    """Delete files a previous install put here; return its backup dirs."""
    m = target / MANIFEST
    if not m.exists():
        return []
    data = json.loads(m.read_text())
    for rel in data["installed"]:
        p = target / rel
        if p.is_dir():
            shutil.rmtree(p)
        elif p.exists():
            p.unlink()
    for d in ("rules/ecc", "hooks/ecc-python"):
        shutil.rmtree(target / d, ignore_errors=True)
    m.unlink()
    return data.get("backups", [])


BLOCK_START = "<!-- claude-setup:start (managed by claude-setup/install.py; edit the repo, not here) -->"
BLOCK_END = "<!-- claude-setup:end -->"


def set_memory_block(target: Path, text: str) -> None:
    """Insert/replace/remove (text='') our section of ~/.claude/CLAUDE.md, leaving the rest alone."""
    p = target / "CLAUDE.md"
    cur = p.read_text(encoding="utf-8") if p.exists() else ""
    if BLOCK_START in cur and BLOCK_END in cur:
        pre, rest = cur.split(BLOCK_START, 1)
        post = rest.split(BLOCK_END, 1)[1]
        cur = (pre.rstrip("\n") + "\n" + post.lstrip("\n")).strip("\n")
    if text:
        cur = (
            cur + "\n\n" if cur else ""
        ) + f"{BLOCK_START}\n{text.strip()}\n{BLOCK_END}"
    if cur.strip():
        p.write_text(cur.strip("\n") + "\n", encoding="utf-8")
    elif p.exists():
        p.unlink()


def install(
    target: Path, with_hook: bool, creative: bool = True, auto_update: bool = False
) -> None:
    target.mkdir(parents=True, exist_ok=True)
    mem = HERE / "CLAUDE-memory.md"
    if mem.exists():
        set_memory_block(target, mem.read_text(encoding="utf-8"))
    backups = remove_ours(target)
    backup = target / f".ecc-backup-{time.strftime('%Y%m%d-%H%M%S')}"
    installed, backed_up = [], []
    plan = [(HERE / d, target / d) for d in ("agents", "commands", "skills")]
    plan.append((HERE / "rules", target / "rules" / "ecc"))
    if with_hook:
        plan.append((HERE / "hooks", target / "hooks" / "ecc-python"))
    if creative:
        plan.append((HERE.parent / "creative-skills", target / "skills"))

    for src_root, dst_root in plan:
        # skills are directories; everything else is files
        items = (
            [p for p in src_root.iterdir()]
            if src_root.name in ("skills", "creative-skills")
            else [p for p in src_root.rglob("*") if p.is_file()]
        )
        for src in items:
            rel = src.relative_to(src_root)
            dst = dst_root / rel
            if dst.exists():
                b = backup / dst.relative_to(target)
                b.parent.mkdir(parents=True, exist_ok=True)
                shutil.move(str(dst), str(b))
                backed_up.append(str(dst.relative_to(target)))
            dst.parent.mkdir(parents=True, exist_ok=True)
            (shutil.copytree if src.is_dir() else shutil.copy2)(src, dst)
            installed.append(str(dst.relative_to(target)))

    settings_path = target / "settings.json"
    settings = load_settings(settings_path)
    before = json.dumps(settings, sort_keys=True)
    strip_hook(settings)
    if with_hook:
        settings.setdefault("hooks", {}).setdefault("PostToolUse", []).append(
            hook_entry(target)
        )
    if auto_update:
        settings.setdefault("hooks", {}).setdefault("SessionStart", []).append(
            update_entry()
        )
    if json.dumps(settings, sort_keys=True) != before:
        if settings_path.exists():
            shutil.copy2(settings_path, target / "settings.json.ecc-bak")
        settings_path.write_text(
            json.dumps(settings, indent=2) + "\n", encoding="utf-8"
        )

    if backed_up:
        backups.append(backup.name)
    (target / MANIFEST).write_text(
        json.dumps(
            {"installed": installed, "hook": with_hook, "backups": backups}, indent=2
        )
    )
    print(f"Installed into {target}")
    print(
        f"  {sum(1 for i in installed if i.startswith('agents'))} agents, "
        f"{sum(1 for i in installed if i.startswith('skills'))} skills, "
        f"{sum(1 for i in installed if i.startswith('commands'))} commands, rules in rules/ecc/"
        + (", ruff hook" if with_hook else "")
    )
    if creative:
        print(
            "  Creative skills: bang-motion, vox-director, painting. Optional extras they use:"
        )
        print(
            "    vox-director: ffmpeg + an Atlas Cloud API key in ATLASCLOUD_API_KEY (paid)"
        )
        print(
            f'    painting: uv (oil); for pencil/ink/watercolor: npm install --prefix "{target / "skills" / "painting" / "dry"}"'
        )
    if backed_up:
        print(
            f"  Replaced {len(backed_up)} existing item(s); originals saved in {backup}"
        )
    print("Restart Claude Code (or start a new session) to load them.")


def uninstall(target: Path) -> None:
    if not (target / MANIFEST).exists():
        sys.exit(f"No ECC-Python install found in {target}.")
    backups = remove_ours(target)
    restored = 0
    for name in reversed(
        backups
    ):  # newest first, so the oldest (your originals) end up on top
        broot = target / name
        if not broot.is_dir():
            continue
        for f in sorted(broot.rglob("*")):
            dst = target / f.relative_to(broot)
            if f.is_file() or (f.is_dir() and f.parent == broot / "skills"):
                if dst.exists():
                    shutil.rmtree(dst) if dst.is_dir() else dst.unlink()
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copytree(f, dst) if f.is_dir() else shutil.copy2(f, dst)
                restored += 1
        shutil.rmtree(broot)
    sp = target / "settings.json"
    if sp.exists():
        s = load_settings(sp)
        strip_hook(s)
        sp.write_text(json.dumps(s, indent=2) + "\n", encoding="utf-8")
    for d in ("agents", "commands", "skills", "hooks", "rules"):
        try:
            (target / d).rmdir()  # only removes it if empty
        except OSError:
            pass
    (target / "settings.json.ecc-bak").unlink(missing_ok=True)
    set_memory_block(target, "")
    print(
        f"Removed ECC-Python from {target}"
        + (f" and restored {restored} file(s) it had replaced." if restored else ".")
    )


if __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    ap.add_argument(
        "--project",
        action="store_true",
        help="install into ./.claude instead of ~/.claude",
    )
    ap.add_argument(
        "--no-hook", action="store_true", help="skip the ruff auto-format hook"
    )
    ap.add_argument(
        "--no-creative",
        action="store_true",
        help="skip bang-motion, vox-director and painting",
    )
    ap.add_argument(
        "--auto-update",
        action="store_true",
        help="add a SessionStart hook that pulls this repo and reinstalls when it changes",
    )
    ap.add_argument("--uninstall", action="store_true")
    a = ap.parse_args()
    t = target_dir(a.project)
    if a.uninstall:
        uninstall(t)
    else:
        install(t, not a.no_hook, not a.no_creative, a.auto_update)
