---
description: Get a second opinion from Grok (xAI API), or run an automated Claude-and-Grok review loop on a task.
argument-hint: "[ask <question> | duo <task> | talk <goal>]"
---

# Grok Command

Uses the scripts in `~/Projects/claude-setup/tools/claude-grok/`. They need an xAI API key in `XAI_API_KEY` or in `~/.config/claude-grok/key`. Never print, echo or commit the key.

## ask

Run `python3 ~/Projects/claude-setup/tools/claude-grok/grok.py "<question>"` and report Grok's answer. Say where you agree and disagree.

## duo

Run `python3 ~/Projects/claude-setup/tools/claude-grok/duo.py "<task>" --dir <project folder>`. Claude drafts, Grok reviews, Claude revises until Grok says APPROVED or 3 rounds pass. Add `--edit` only if the user asked for file changes. Summarise the result and give the transcript path printed on stderr.

## talk

Run `python3 ~/Projects/claude-setup/tools/claude-grok/talk.py "<goal>" --dir <project folder> [--turns 6] [--context FILE ...]`. This is an open back-and-forth: both sides remember earlier turns and either can end it with DONE. Grok cannot see the disk, so pass any files it needs with `--context`. Add `--edit` only if the user asked for file changes. Report the outcome and the transcript path.

## Rules

- If the key is missing, tell the user how to add it. Do not ask them to paste it in chat.
- Anything sent to Grok leaves the Mac. Do not send secrets or private notes from the Obsidian vault.
- If no mode is given, use `ask`.

Request: $ARGUMENTS
