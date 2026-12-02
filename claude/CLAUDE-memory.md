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
