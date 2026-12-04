# My Claude setup (claude-setup repo)

My agents, skills, commands, rules and hooks come from the public GitHub repo
`yasharberenji5-collab/claude-setup`. It is the single source of truth for every Claude Code
session I use: cloud sessions install it at startup, and my Mac pulls it at session start.

## When I send you a new tool, skill, repo, or video about one

1. Identify the actual tool (for a video, read the frames; find the real repo; say plainly if the
   exact tool isn't public and offer the closest public, permissively licensed equivalent).
2. Review it before adopting: license (skip non-commercial/unclear ones), size, hooks or scripts
   that run automatically, network calls, anything that reads credentials.
3. Adapt it: keep what fits my work (mostly Python; also an iOS app in Swift), drop what
   duplicates built-in Claude Code features, fix references to things that aren't included.
4. Add it to the claude-setup repo (skills -> `claude/skills/` or `creative-skills/`, agents ->
   `claude/agents/`, commands -> `claude/commands/`), update README.md, test `install.py` in a
   scratch folder, then commit and push. If the session doesn't have the repo, attach it with
   add_repo (push access).
5. Tell me what was added, what was left out and why, and anything I need to install or pay for.

## Where my stuff lives

- My projects are in `~/Projects` on my Mac (LiftingApp, clip-pipeline, clip-work, clipbot).
  Remote Control shares that folder with cloud sessions.
- Never put secrets, API keys or personal details in the claude-setup repo: it is public.

## Memory: my Obsidian vault

- My Obsidian vault on my Mac is your long-term memory: `~/yashar` (if it has moved, its path is
  in `~/Library/Application Support/obsidian/obsidian.json`). Its index note is `Claude Memory.md`.
- When I say "learn this", "remember this" or similar, save it as a note in the vault: one note per
  topic, dated, in a folder per topic, and add a one-line link to it in `Claude Memory.md`. Personal
  and business details go there, never in this repo.
- Before working on something I may have notes on (a business, a project, a plan), read
  `Claude Memory.md` first.
- From a cloud session, attach my Mac (list_computer_folders, then request_computer_folder for
  Projects) and read the vault with `_host`. It is outside `~/Projects`, so my Mac may ask me
  first. If the Mac isn't online, tell me instead of guessing what the notes say.
