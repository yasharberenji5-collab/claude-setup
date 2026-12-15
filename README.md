# claude-setup

My Claude Code setup, in one place. Every session I use installs it from this repo:
- **Cloud sessions** run [`cloud-setup.sh`](cloud-setup.sh) at startup.
- **My Mac** runs `python3 install.py --auto-update` once. After that, [`update.sh`](update.sh) pulls this repo at the start of each session and reinstalls whenever something changed.
- **Standing instructions**: [`claude/CLAUDE-memory.md`](claude/CLAUDE-memory.md) is installed as a marked section of `~/.claude/CLAUDE.md`. It tells Claude how to review and add new tools to this repo, and that my Obsidian vault on the Mac is its memory ("learn this" saves a note there, never here). Anything else in that file is left alone.

Don't put secrets in this repo: it's public.

---

# ECC: Python + Swift edition

A trimmed-down version of [ECC](https://github.com/affaan-m/ECC) v2.2.3 (MIT, by Affaan Mustafa) for Claude Code, focused on Python, plus its Swift/iOS pack for the iPhone app.
It keeps the parts that help with Python and Swift work and drops the rest: other languages, the hook runtime that runs on every tool call, and ECC's own tooling.

## Install

Needs Python 3.8+. Unzip, then:

```bash
python3 install.py            # all your projects (~/.claude)
python3 install.py --project  # run inside a repo: only that repo (./.claude), can be committed
python3 install.py --no-hook  # skip the ruff auto-format hook
python3 install.py --no-creative  # skip the video, drawing and YouTube skills below
python3 install.py --uninstall
```

On Windows use `python` instead of `python3`. Restart Claude Code afterwards.
If you already have a file with the same name, the installer backs it up first and puts it back when you uninstall.

## What's included

**Agents (20).** Claude hands work to these automatically, or you can ask for one by name:
planner, architect, code-explorer, code-reviewer, **python-reviewer**, **django-reviewer**, **fastapi-reviewer**, **mle-reviewer**, database-reviewer, build-error-resolver, **pytorch-build-resolver**, tdd-guide, security-reviewer, silent-failure-hunter, refactor-cleaner, performance-optimizer, doc-updater, docs-lookup, **swift-reviewer**, **swift-build-resolver**

**Slash commands (9):**
`/plan` · `/feature-dev` · `/python-review` · `/fastapi-review` · `/build-fix` · `/test-coverage` · `/refactor-clean` · `/update-docs` · `/grok`

**Skills (49).** These load on their own when relevant:
python-patterns, python-testing, pytorch-patterns, django-patterns / -tdd / -security / -verification / -celery, fastapi-patterns, mle-workflow, tdd-workflow (rewritten for pytest / uv / poetry), coding-standards, error-handling, api-design, backend-patterns, database-migrations, postgres-patterns, docker-patterns, git-workflow, search-first, verification-loop, generating-python-installer, regex-vs-llm-structured-text

Swift/iOS: **swiftui-patterns**, **liquid-glass-design** (iOS 26 glass UI), **swift-concurrency-6-2**, **swift-actor-persistence**, **swift-protocol-di-testing**

Swift/iOS, added Dec 2026 (see "Skills added from a full search" below): **swiftui-pro**, **swiftdata-pro**, **swift-testing-pro**, **swift-concurrency**, **swiftui-performance-audit**, **app-store-changelog**

Working method: **systematic-debugging**, **grilling**, **handoff**. Design and writing: **frontend-design**, **humanizer**

Phone control: **phone-harness** (see below)

Claude and Grok together: `/grok` and `tools/claude-grok/` (see below)

Finding and checking skills: **skill-vetting** (see below)

Business ideas: **business-brief-review** reads a business plan, partner or investor pitch, or offer as the person it's for, and says what they'll push on: the alternative the buyer already has, whether the pricing matches the claims, the cheapest test of demand, who does the work, legal limits, and fixes to the writing. Written for this setup; it looks up competitors and rules instead of guessing. Needs nothing installed.

3D on the web: **threejs-fundamentals**, **-geometry**, **-materials**, **-lighting**, **-interaction**, **-performance**, **-loaders**, from [CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) (MIT, unchanged, license copied into each folder). Added for the 3D recovery body map. Left out: animation, textures, shaders, postprocessing, asset pipeline, react-three-fiber.

**Rules.** `rules/ecc/common` (style, testing, security, git) plus `rules/ecc/python` and `rules/ecc/swift`. The Python rules apply only to `*.py` files, the Swift rules only to `*.swift` files. No Swift hooks are installed.

**One hook, opt-in per project.** After Claude edits a `.py` file, it runs `ruff check --fix` and `ruff format` and shows Claude any lint it couldn't fix, but **only if that project has a ruff config** (`ruff.toml`, `.ruff.toml`, or a `pyproject.toml` with `[tool.ruff]`). Projects without one are never restyled. To opt a project in, add a `ruff.toml` (it can be empty). If neither `ruff` nor `uvx` is installed, the hook does nothing.

## Plugins and MCP servers (`plugins.sh`)

Run `./plugins.sh` once on the Mac (cloud sessions run it from `cloud-setup.sh`). It is safe to re-run. Picked from a Dec 2026 search of the official plugin directory and the "best MCP servers for Claude Code" roundups, then filtered for Python + Swift + video work.

| What | Where | Why | Needs |
|---|---|---|---|
| **pyright-lsp** (Anthropic plugin) | everywhere | Claude sees Python type errors right after each edit. No context cost. | `pyright` (the script installs it with npm or pip) |
| **context7** (Upstash plugin, MIT) | everywhere | Current, version-specific library docs. The `docs-lookup` agent was already written for it. | Free; sign in to Context7 when asked. Your doc queries go to Upstash's server. |
| **swift-lsp** (Anthropic plugin) | Mac | Swift diagnostics, go-to-definition and types for LiftingApp. | Xcode (provides `sourcekit-lsp`) |
| **MobileBuildMCP** 2.7.1 (Sentry, MIT; formerly XcodeBuildMCP) | Mac | Build, test and run LiftingApp in the Simulator, read its logs, without opening Xcode. | Node 18+, Xcode 16+. Its Sentry crash reporting is switched off. |
| **kinocut** 2.0.1 (Apache-2.0; formerly mcp-video) | `./plugins.sh --video` inside a clip project | Trim, join, caption and grade clips through FFmpeg, guardrailed, local, no account. ~80 tools, so it's added per project, not globally. | `ffmpeg`, `uv` |

Versions are pinned at the top of `plugins.sh`.

**Left out:** GitHub MCP (the `gh` CLI already covers it), Playwright (cloud sessions already have a browser; little web work here), and code-review / commit / security plugins (built into Claude Code as `/code-review`, `/security-review`, `/simplify`).

**claude.ai connectors** (not in this repo, connect them at claude.ai → Settings → Connectors): Dropbox and Google Drive are already connected. Worth adding: **Context7** (docs in the Claude app too), **vidIQ** (YouTube/TikTok research for the clip projects), **Sentry** (only if LiftingApp reports crashes to Sentry).

## Skills added from a full search (Dec 2026)

A sweep of GitHub, skills.sh roundups and the official plugin directory for anything worth adding on top of the above. Eleven repos were fetched into a scratch folder and read; eleven skills from six of them were kept. All are plain text apart from one 30-line git script, none install hooks, and none need an account or a paid key. Each folder keeps its upstream licence.

| Skill | What it's for | Source |
|---|---|---|
| **swiftui-pro** | Reviews SwiftUI code for deprecated API, navigation, accessibility, performance and data-flow mistakes. | [twostraws/SwiftUI-Agent-Skill](https://github.com/twostraws/SwiftUI-Agent-Skill) (MIT, Paul Hudson) |
| **swiftdata-pro** | SwiftData rules: model design, predicates, indexing, CloudKit limits, actor boundaries. LiftingApp imports SwiftData in 41 files. | [twostraws/SwiftData-Agent-Skill](https://github.com/twostraws/SwiftData-Agent-Skill) (MIT) |
| **swift-testing-pro** | Swift Testing (`@Test`, `#expect`), async tests, moving off XCTest. LiftingApp has 28 Swift Testing files and 8 XCTest ones. | [twostraws/Swift-Testing-Agent-Skill](https://github.com/twostraws/Swift-Testing-Agent-Skill) (MIT) |
| **swift-concurrency** | The deep reference: actors, Sendable, tasks, async sequences, Swift 6 migration, Core Data, testing. The existing `swift-concurrency-6-2` stays as the short version. | [AvdLee/Swift-Concurrency-Agent-Skill](https://github.com/AvdLee/Swift-Concurrency-Agent-Skill) (MIT, Antoine van der Lee) |
| **swiftui-performance-audit** | Finds the cause of janky scrolling, hangs and excess view updates from code, then tells you what to capture in Instruments. | [Dimillian/Skills](https://github.com/Dimillian/Skills) (MIT, Thomas Ricouard) |
| **app-store-changelog** | Turns the commits since the last git tag into App Store "What's New" text. | Dimillian/Skills |
| **systematic-debugging** | Find the root cause before proposing a fix; stop and rethink after three failed fixes. | [obra/superpowers](https://github.com/obra/superpowers) (MIT, Jesse Vincent) |
| **grilling** | Say "grill me": Claude interviews you about a plan, one round of numbered questions at a time, each with its recommended answer. | [mattpocock/skills](https://github.com/mattpocock/skills) (MIT) |
| **handoff** | `/handoff`: writes a summary of the conversation for a fresh session to continue from. Only runs when you ask. | mattpocock/skills |
| **frontend-design** | Web pages that don't look templated: palette, type and layout chosen for the subject. For the content-agents site. | [anthropics/skills](https://github.com/anthropics/skills) (Apache-2.0) |
| **humanizer** | Rewrites text to remove the habits that mark it as AI-written, without changing what it says. For scripts, captions and store text. | [blader/humanizer](https://github.com/blader/humanizer) (MIT, Siqi Chen) |

- **Changed:** swift-concurrency had 80 links to the author's paid course, which were removed, along with fixes to four out-of-date or wrong statements (Xcode version for Swift 6.2 settings, `Observations` described as unreleased, `Task.checkCancellation()` described as suspending). The three twostraws skills told Claude to recommend each other's GitHub pages; those lines now point at the installed skills. A line in swift-testing-pro telling Claude not to second-guess the skill was removed. systematic-debugging now points at `tdd-workflow` and `verification-loop` instead of superpowers skills that aren't here, and its npm-only bisection script was replaced with a pytest note. Codex metadata, icons and plugin manifests were dropped throughout.
- **Worth knowing:** swiftui-pro states that iOS 27, Xcode 27.1 and Swift 6.4 exist and gives advice for them. It checks the project's deployment target first.
- **Left out:** the rest of superpowers (its planning, TDD, review and worktree skills duplicate ECC's and Claude Code's own, and it installs a hook that runs every session); Trail of Bits skills (CC BY-SA licence, and modern-python installs shims that intercept `pip` and `python`); Remotion skills (no project uses Remotion; bang-motion covers motion graphics); Anthropic's webapp-testing and mcp-builder (no web app or MCP server to build yet); Dimillian's ios-debugger-agent (written for the old XcodeBuildMCP tool names; MobileBuildMCP describes its own tools); big bundles such as alirezarezvani/claude-skills (410 skills; each installed skill costs context in every session); usage meters and status lines (`/usage` and `/statusline` are built in).
- **Not run:** SkillSpector. The session's safety check blocked it, so the review was by reading: every file of every kept skill, the two largest sets by separate reviewers.

## phone-harness (from a TikTok by @nsaraevhq)

[phone-harness](https://github.com/phone-harness/phone-harness) v0.3.3 (MIT, by shawn pana) lets Claude tap, scroll, type and read a real phone: an iPhone through the Mac's iPhone Mirroring window, or an Android over adb. Only its skill file is included, with a short setup section added at the top.

- **Not installed for you:** the skill tells Claude to install the CLI the first time it's needed: `brew install uv`, then `uv tool install --python 3.12 phone-harness==0.3.3`. Android also needs `brew install android-platform-tools`.
- **Telemetry:** the CLI sends usage data to PostHog by default, including the task and part of the output, which can contain text from your phone screen. The skill tells Claude to run `phone-harness config set telemetry false` before anything else.
- **Cloud phones** (Phone Harness Cloud) are paid, about $20 a month or more. The skill tells Claude not to use them unless you ask.
- **iPhone needs:** macOS 15+, an iOS 18+ iPhone paired in iPhone Mirroring, and Accessibility + Screen Recording permission for the app that runs Python. You connect and unlock the phone yourself.

## skill-vetting (from a TikTok by @nathanhodgson.ai)

The video recommends two tools: **find-skills** ([vercel-labs/skills](https://github.com/vercel-labs/skills), MIT), which searches the skills.sh registry, and **SkillSpector** ([NVIDIA/SkillSpector](https://github.com/NVIDIA/SkillSpector), Apache-2.0), which scans a skill for prompt injection, data theft and supply-chain tricks. Both are real and permissively licensed. Neither is copied in as-is; `skill-vetting` is one skill written for this setup that uses both:

1. Search with `npx skills find` (read-only) and GitHub.
2. Fetch the candidate into a scratch folder without running anything.
3. Scan it with SkillSpector's offline mode (`--no-llm`: no API key, nothing leaves the machine).
4. Read every file against a checklist (licence, auto-run scripts, network, credentials, instructions aimed at Claude).
5. Add it through this repo.

- **Changed from find-skills:** its step that installs with `npx skills add -g -y` is replaced by "never run `npx skills add`". That command drops a skill straight into `~/.claude/skills` with no review, and this repo would not know about it.
- **SkillSpector is not installed by this repo.** The skill runs it on demand with `uvx` from NVIDIA's GitHub repo and asks first, because it means running a downloaded tool. It needs `uv` and Python 3.12 or 3.13. Its optional model-based scan needs a paid API key and sends the skill's text to that provider; the skill only uses it if asked.
- **Not verified:** the video's claim that 1 in 20 skills is malicious, and SkillSpector itself has not been run from this setup yet.

## YouTube skills (from a TikTok by @benkimball.ai)

The video's "top five Claude skills for YouTube" are real and free: all are in [ravsau/youtuber-skills](https://github.com/ravsau/youtuber-skills) (MIT, by CloudYeti). The repo is plain text, 14 small files with no scripts, hooks or downloads, so there was nothing to scan beyond reading it. It is a small repo (13 stars when added), so every file was read in full first. Six skills are installed with the creative skills:

| Skill | Give it | Get back |
|---|---|---|
| **youtube-outliers** | a niche or channels | videos that beat their channel's average 3x or more, the format behind each, 3 adaptations |
| **youtube-packaging** | a topic | 5 title + thumbnail pairs, checked for truth and readability, one pick and a backup |
| **youtube-script** | a packaged title and key points | a timed hook + setup, tension, payoff script |
| **youtube-retention** | a retention curve | the curve's shape, where viewers leave, a timestamped fix list |
| **youtube-comments-to-ideas** | a video's comments | 5 video ideas, each tied to the comment that proves demand |
| **youtube-virality-gate** | a finished video plan | 8 pass/fail checks and a ship, fix or kill verdict (not in the video, added because it checks for templated mass uploads) |

- **Changed:** outliers now says an outlier is a topic signal and never a video to copy, and shows how to list view counts with `yt-dlp`. Retention's benchmark table is labelled as the author's rules of thumb, with measured reference points beside it. Script gained notes for narrated videos with no one on camera, and a rule that every factual line needs a source. Retention and comments read from the content-agents project when it is signed in to YouTube, instead of the left-out youtube-connect skill.
- **Left out:** youtube-connect (it sets up read-only YouTube API access; the content-agents project already has its own sign-in), and youtube-lane, -description, -edit-list, -shorts, -channel-audit and -monetization, which overlap with the research and instructions already in content-agents. Say if you want any of them.
- **Costs nothing** and needs nothing installed.

## Creative skills (from a second video)

These three come from a TikTok by @jackroberts___. Each is a full copy of a public, MIT-licensed repo, with credit kept.

| Skill | What it does | Needs | Source |
|---|---|---|---|
| **bang-motion** | Cinematic motion graphics as a single `index.html` (GSAP): promos, intros, kinetic typography, explainers. Can export to MP4. Its docs are in Indonesian; Claude reads them and replies in English. | A browser. Node or Puppeteer only for MP4 export. | [bangtutorial/bang-motion](https://github.com/bangtutorial/bang-motion) |
| **vox-director** | Topic in, Vox-style paper-collage explainer video out: script, keyframes, motion, voice-over, captions. | `ffmpeg`, Python + Pillow, and a **paid** Atlas Cloud API key (`ATLASCLOUD_API_KEY`). | [Alisa0808/vox-director](https://github.com/Alisa0808/vox-director) |
| **painting** | Claude paints in code (oil, watercolor, pencil, ink) with no image model, then critiques its own work and repaints. | `uv` for oil. Node 18+ and Chrome, plus `npm install --prefix ~/.claude/skills/painting/dry`, for the dry media. | [bosphorify/claude-painting-skill](https://github.com/bosphorify/claude-painting-skill) |

**This isn't exactly what the video shows.** Only Bang Motion is the same tool. The video's "Video Auto" (which used a MUAPI key) and "Claude Drawing" skills aren't public anywhere I could find, so vox-director and painting are the closest public equivalents. If you get the video's own links, I can swap them in.

## What changed from upstream ECC

- The Swift pack (5 skills, the swift rules, swift-reviewer and swift-build-resolver) was added after a TikTok about ECC (@saraev.clips), unchanged except that `rules/swift/hooks.md` now says no Swift hooks are installed.
- About 50 language and stack packs not related to Python or Swift were dropped, along with ECC's own tooling (session manager, cost tracker, "instincts", multi-model orchestration and the like).
- ECC's 20+ Node hooks, which fire on every Bash, Edit, Write and MCP call, were swapped for the single ruff hook above.
- These were left out because Claude Code already has its own version: `/code-review`, `/security-review`, `/simplify`, deep-research.
- `tdd-workflow` now finds Python test runners instead of npm, pnpm or bun. `/plan` no longer points to commands that aren't included. `docker-patterns` no longer has ECC's internal installer-harness section. `/quality-gate` was removed because it needed the ECC runtime.

## Desktop apps on the Mac (from a TikTok by @theromanknox)

Not Claude skills: free GitHub replacements for paid apps, installed on the Mac in Dec 2026. Nothing in this repo installs them; this is the record of what is there and how to put it back.

| App | Replaces | Install | Notes |
|---|---|---|---|
| [AppFlowy](https://github.com/AppFlowy-IO/AppFlowy) (AGPL-3.0) | Notion | `brew install --cask appflowy` | Notarized. Works offline; its cloud sync is optional. |
| [Cap](https://github.com/CapSoftware/Cap) (AGPL-3.0, parts MIT) | Loom | `brew install --cask cap` | Notarized. Local recording is free; share links use Cap's paid cloud or your own server. |
| [OpenWhispr](https://github.com/OpenWhispr/openwhispr) (MIT) | Wispr Flow | `brew install --cask openwhispr` | Notarized. Pick a local model for offline dictation. |
| [VoiceStudio](https://github.com/debpalash/VoiceStudio) (AGPL-3.0) | ElevenLabs | `brew tap debpalash/tap && brew install --cask debpalash/tap/voicestudio` | Notarized. The default OmniVoice model weights are non-commercial (CC-BY-NC): pick another engine for monetised videos. |

- **Downloaded, not installed:** Open Higgsfield ([Open-Generative-AI](https://github.com/Anil-matcha/Open-Generative-AI), MIT). Its DMG is in `~/Downloads/open-generative-ai/`. The app is not notarized by Apple, so macOS blocks it until you allow it yourself. Cloud generations are paid through your own Muapi key; its bundled local image models are free.
- **Left out:** OpenSEO (keyword data is pay-per-use through DataForSEO), OpenProject, Cal.diy and Chatwoot (each is a web server plus database that has to stay running, and the last two only help if the Mac is reachable from the internet).

## Claude and Grok together

`tools/claude-grok/` lets Claude and Grok work on a task automatically. It uses the xAI API, because the Grok app itself cannot be automated. The API is billed separately from any Grok or X subscription.

- `grok.py "question"` asks Grok one question.
- `duo.py "task" --dir <folder> [--rounds 3] [--edit]` has Claude draft, Grok review and Claude revise until Grok replies APPROVED. Transcripts go to `tools/claude-grok/runs/` (ignored by git).
- `talk.py "goal" --dir <folder> [--turns 6] [--context FILE ...] [--edit]` is an open back-and-forth. Claude keeps its memory through a resumed `claude -p` session, Grok through the message history. Either ends it with `DONE:`.
- Put your key in `XAI_API_KEY` or in `~/.config/claude-grok/key` (`chmod 600`). Never put it in this repo.
- Use it as `/grok ask ...`, `/grok duo ...` or `/grok talk ...`.
