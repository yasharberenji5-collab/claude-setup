#!/bin/bash
# Setup script for Claude Code cloud environments (claude.ai/code -> environment -> Edit -> Setup script).
# Installs the latest claude-setup into ~/.claude at the start of every new cloud session.
# Never blocks a session from starting.
rm -rf /tmp/claude-setup
if git clone -q --depth 1 https://github.com/yasharberenji5-collab/claude-setup /tmp/claude-setup; then
  python3 /tmp/claude-setup/install.py >/dev/null 2>&1 || true
  bash /tmp/claude-setup/plugins.sh >/dev/null 2>&1 || true
fi
command -v ruff >/dev/null || pip install -q ruff >/dev/null 2>&1 || true
rm -rf /tmp/claude-setup
exit 0
