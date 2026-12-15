#!/usr/bin/env python3
"""Automated Claude <-> Grok loop. Stdlib only, Python 3.9+.

Claude (via `claude -p`) drafts, Grok (xAI API) critiques, Claude revises,
until Grok replies APPROVED or the round limit is hit. The full exchange is
saved to runs/<timestamp>.md next to this file.

Usage:
  duo.py "task description" [--rounds 3] [--dir /path/to/project] [--edit]

--dir   run Claude inside that folder so it can read the project.
--edit  let Claude edit files in --dir (acceptEdits). Off by default.
"""
import argparse
import datetime
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import grok  # noqa: E402

APPROVED = "APPROVED"
CLAUDE_TIMEOUT_SECONDS = 900
RUNS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs")

REVIEWER_SYSTEM = (
    "You are a rigorous reviewer working with another AI (Claude). Check the "
    "latest answer against the task. List concrete problems and fixes, "
    "briefly. If it is correct and complete, reply with the single word "
    + APPROVED + " and nothing else."
)


def run_claude(prompt, workdir, allow_edits):
    command = ["claude", "-p", prompt]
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
    return result.stdout.strip()


def duo(task, rounds, workdir, allow_edits):
    log = ["# Task\n\n" + task + "\n"]
    answer = run_claude(task, workdir, allow_edits)
    log.append("## Claude (draft)\n\n" + answer + "\n")
    for number in range(1, rounds + 1):
        review = grok.ask(
            "Task:\n" + task + "\n\nClaude's latest answer:\n" + answer,
            system=REVIEWER_SYSTEM,
        )
        log.append("## Grok (review %d)\n\n%s\n" % (number, review))
        if review.strip().upper().startswith(APPROVED):
            break
        answer = run_claude(
            "Task:\n%s\n\nYour previous answer:\n%s\n\nGrok's review:\n%s\n\n"
            "Fix what is valid, push back on what is wrong, and give the "
            "full revised answer." % (task, answer, review),
            workdir,
            allow_edits,
        )
        log.append("## Claude (revision %d)\n\n%s\n" % (number, answer))
    return answer, "\n".join(log)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--rounds", type=int, default=3)
    parser.add_argument("--dir", default=os.getcwd())
    parser.add_argument("--edit", action="store_true")
    args = parser.parse_args()

    answer, log = duo(args.task, args.rounds, args.dir, args.edit)
    os.makedirs(RUNS_DIR, exist_ok=True)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    path = os.path.join(RUNS_DIR, stamp + ".md")
    with open(path, "w") as handle:
        handle.write(log)
    print(answer)
    print("\n[transcript: %s]" % path, file=sys.stderr)


if __name__ == "__main__":
    main()
