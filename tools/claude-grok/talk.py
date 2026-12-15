#!/usr/bin/env python3
"""Open-ended back-and-forth between Claude and Grok. Stdlib only, Python 3.9+.

Both sides keep their memory across turns: Claude through a resumed
`claude -p` session, Grok through the message history sent on every call.
Either side ends the talk by starting a line with "DONE:" and a summary.

Usage:
  talk.py "goal" [--turns 6] [--dir /path/to/project] [--context FILE ...] [--edit]

--turns    max Claude+Grok exchanges (default 6).
--dir      folder Claude works in, so it can read the project.
--context  files whose text is shown to Grok (it cannot see your disk).
--edit     let Claude edit files in --dir (acceptEdits). Off by default.
Transcript: runs/talk-<timestamp>.md next to this file.
"""
import argparse
import datetime
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grok  # noqa: E402

DONE = "DONE:"
CLAUDE_TIMEOUT_SECONDS = 900
MAX_CONTEXT_BYTES = 40_000
RUNS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs")

CLAUDE_ROLE = (
    "You are talking with Grok, another AI, to reach a goal together. "
    "Keep each message short and concrete. Push back when Grok is wrong. "
    "When the goal is met, start a line with DONE: followed by a short summary."
)
GROK_ROLE = (
    "You are talking with Claude, another AI that can read the project and "
    "run code. Work with it toward the goal. Keep each message short and "
    "concrete, push back when Claude is wrong, and ask it to check facts you "
    "cannot see. When the goal is met, start a line with DONE: followed by a "
    "short summary."
)


def is_done(text):
    return any(line.strip().startswith(DONE) for line in text.splitlines())


def claude_turn(prompt, workdir, allow_edits, session_id):
    command = ["claude", "-p", prompt, "--output-format", "json"]
    if session_id:
        command += ["--resume", session_id]
    else:
        command += ["--append-system-prompt", CLAUDE_ROLE]
    if allow_edits:
        command += ["--permission-mode", "acceptEdits"]
    result = subprocess.run(
        command,
        cwd=workdir,
        capture_output=True,
        text=True,
        timeout=CLAUDE_TIMEOUT_SECONDS,
    )
    if result.returncode != 0:
        raise SystemExit("claude failed: " + result.stderr.strip()[:500])
    data = json.loads(result.stdout)
    return data["result"].strip(), data["session_id"]


def read_context(paths):
    chunks = []
    used = 0
    for path in paths:
        with open(os.path.expanduser(path), errors="replace") as handle:
            text = handle.read(MAX_CONTEXT_BYTES - used)
        used += len(text)
        chunks.append("--- %s ---\n%s" % (path, text))
        if used >= MAX_CONTEXT_BYTES:
            break
    return "\n\n".join(chunks)


def talk(goal, turns, workdir, allow_edits, context_paths):
    system = GROK_ROLE + "\n\nGoal: " + goal
    if context_paths:
        system += "\n\nFiles Claude shared with you:\n" + read_context(context_paths)
    history = [{"role": "system", "content": system}]
    log = ["# Goal\n\n" + goal + "\n"]
    session_id = None
    claude_msg, session_id = claude_turn(
        "Goal: %s\n\nOpen the conversation with Grok: say what you will "
        "check first and what you need from it." % goal,
        workdir, allow_edits, session_id,
    )
    for number in range(1, turns + 1):
        log.append("## Claude (%d)\n\n%s\n" % (number, claude_msg))
        if is_done(claude_msg):
            break
        history = history + [{"role": "user", "content": claude_msg}]
        grok_msg = grok.chat(history)
        history = history + [{"role": "assistant", "content": grok_msg}]
        log.append("## Grok (%d)\n\n%s\n" % (number, grok_msg))
        if is_done(grok_msg):
            break
        claude_msg, session_id = claude_turn(
            "Grok says:\n\n" + grok_msg, workdir, allow_edits, session_id
        )
    return "\n".join(log)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("goal")
    parser.add_argument("--turns", type=int, default=6)
    parser.add_argument("--dir", default=os.getcwd())
    parser.add_argument("--context", nargs="*", default=[])
    parser.add_argument("--edit", action="store_true")
    args = parser.parse_args()

    log = talk(args.goal, args.turns, args.dir, args.edit, args.context)
    os.makedirs(RUNS_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = os.path.join(RUNS_DIR, "talk-" + stamp + ".md")
    with open(path, "w") as handle:
        handle.write(log)
    print(log)
    print("\n[transcript: %s]" % path, file=sys.stderr)


if __name__ == "__main__":
    main()
