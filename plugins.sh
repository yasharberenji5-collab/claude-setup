#!/bin/bash
# Installs the Claude Code plugins and MCP servers picked for my projects. Safe to re-run:
# anything already installed is skipped.
#
#   ./plugins.sh          pyright-lsp + context7 everywhere; swift-lsp + MobileBuildMCP on a Mac
#   ./plugins.sh --video  also add the kinocut video-editing MCP to the CURRENT project only
#                         (run it inside clip-pipeline, clip-work or clipbot)
#
# Versions are pinned. Bump them here after checking the release notes.
set -u

MOBILEBUILDMCP_VERSION="2.7.1"
KINOCUT_VERSION="2.0.1"

if ! command -v claude >/dev/null; then
  echo "claude CLI not found; install Claude Code first." >&2
  exit 1
fi

is_mac() { [ "$(uname)" = "Darwin" ]; }

install_plugin() {
  local name="$1"
  if claude plugin list 2>/dev/null | grep -q "> ${name}@"; then
    echo "ok    plugin ${name} (already installed)"
    return
  fi
  # The official marketplace is called claude-plugins-official on a Mac and
  # anthropic-plugin-directory in cloud sessions, so try both.
  if claude plugin install "${name}@claude-plugins-official" -y >/dev/null 2>&1 \
    || claude plugin install "${name}" -y >/dev/null 2>&1; then
    echo "added plugin ${name}"
  else
    echo "FAIL  plugin ${name}: try /plugin install ${name} inside Claude Code" >&2
  fi
}

add_mcp() {
  local name="$1"
  shift
  if claude mcp get "${name}" >/dev/null 2>&1; then
    echo "ok    mcp ${name} (already configured)"
    return
  fi
  if claude mcp add "$@" >/dev/null 2>&1; then
    echo "added mcp ${name}"
  else
    echo "FAIL  mcp ${name}" >&2
  fi
}

# --- Python: type errors after every edit -----------------------------------------------------
install_plugin pyright-lsp
if ! command -v pyright-langserver >/dev/null; then
  if command -v npm >/dev/null; then
    npm install -g --silent pyright >/dev/null 2>&1 && echo "added pyright language server (npm)"
  else
    python3 -m pip install -q --user pyright >/dev/null 2>&1 && echo "added pyright language server (pip)"
  fi
fi

# --- Current library docs (also what the docs-lookup agent expects) --------------------------
install_plugin context7

# --- iOS (LiftingApp): Mac only --------------------------------------------------------------
if is_mac; then
  install_plugin swift-lsp   # uses sourcekit-lsp from Xcode
  # The server name must come before -e, which otherwise swallows it as a value.
  add_mcp MobileBuildMCP -s user MobileBuildMCP \
    -e MOBILEBUILDMCP_SENTRY_DISABLED=true -e XCODEBUILDMCP_SENTRY_DISABLED=true \
    -- npx -y "mobilebuildmcp@${MOBILEBUILDMCP_VERSION}" mcp
fi

# --- Video editing for the clip projects: per project, opt-in --------------------------------
if [ "${1:-}" = "--video" ]; then
  command -v ffmpeg >/dev/null || echo "note: kinocut needs ffmpeg (brew install ffmpeg)" >&2
  command -v uvx >/dev/null || echo "note: kinocut needs uv (brew install uv)" >&2
  add_mcp kinocut -s project kinocut -- uvx --from "kinocut==${KINOCUT_VERSION}" kino --mcp
fi

echo "Done. Restart Claude Code to load new plugins."
