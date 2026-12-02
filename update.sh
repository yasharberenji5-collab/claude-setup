#!/bin/bash
# Pull the latest claude-setup and reinstall if anything changed.
# Runs from a SessionStart hook (python3 install.py --auto-update). Never blocks a session.
D="$(cd "$(dirname "$0")" && pwd)"
old="$(git -C "$D" rev-parse HEAD 2>/dev/null)"
timeout 20 git -C "$D" pull -q --ff-only >/dev/null 2>&1 || exit 0
new="$(git -C "$D" rev-parse HEAD 2>/dev/null)"
if [ "$old" != "$new" ] || [ "$1" = "--force" ]; then
  python3 "$D/install.py" --auto-update >/dev/null 2>&1 || true
fi
exit 0
