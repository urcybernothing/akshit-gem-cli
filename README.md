# ROOTXAKSHIT — Android AI Developer CLI for Termux

**ROOTXAKSHIT | Your Android. Your Terminal. Your AI Workflow.**

ROOTXAKSHIT (command: `agx`) is an Android-first, Termux-compatible developer workstation CLI for managing AI coding-agent commands, project workspaces, Git, local notes and reusable skills packs.

It is an independent open-source project—not affiliated with AntiGem, Google, Anthropic, OpenAI, DeepSeek or any AI provider. Third-party agent applications and accounts are configured separately by the user.

[![CI](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

## Project status

Current development build: **v0.3.0-alpha.6**. It adds project context, local run history, MCP configuration export and GitHub account authentication using the official Device Flow or a hidden-prompt PAT fallback. MCP tools are still executed by the provider CLI, not by ROOTXAKSHIT itself. Session history is not provider-native resume.

## Features

- Designed for Android + Termux; no root required.
- Discover and configure coding-agent CLI commands.
- Choose a default agent and launch interactive or one-shot sessions.
- Save, switch and inspect named project workspaces.
- Read-only project inventory with dependency/build folders excluded.\n- Auto-detect and run existing Python, Node.js, Go and Rust test suites without installing packages.
- Run Git commands in a selected workspace.
- Keep local notes on-device.
- Install built-in skills or import your own Markdown instruction packs.
- Register local MCP stdio servers and export provider-native project configs for Claude Code and Gemini CLI.
- Connect a GitHub account using browser/device authorization or a manually entered PAT; store credentials locally with owner-only permissions.
- No mandatory third-party Python dependencies.

## Install on Android / Termux

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/urcybernothing/akshit-gem-cli.git
cd akshit-gem-cli
python -m pip install --upgrade .
agx setup
agx doctor
```

Run `agx` to open the command center.

## Quick start

```bash
mkdir -p ~/projects/demo
agx project add demo ~/projects/demo
agx project scan demo
agx plugin search
agx plugin install termux-android
agx plugin list
agx agent configure opencode opencode run
agx agent default opencode
agx doctor
agx shell --project demo
agx run --project demo --skill python-pro "Review this code and suggest tests"
agx sessions list
agx mcp add github --env GITHUB_PERSONAL_ACCESS_TOKEN npx -y @modelcontextprotocol/server-github
agx mcp doctor
agx mcp export --format gemini --project demo
agx github login  # Uses the built-in ROOTXAKSHIT GitHub App; no setup needed
agx github status
agx git --project demo status
agx notes add "Review API error handling"
agx notes list
```

## Configure an AI agent

ROOTXAKSHIT does not install or authenticate third-party agent programs. Install an agent from its official source, then configure the executable and any fixed arguments:

```bash
agx agent configure myagent my-agent-cli --model fast
agx agent default myagent
agx doctor
agx shell
agx run "Explain this project"
```

The configure command stores an argument list, not a shell command string. ROOTXAKSHIT invokes processes without a shell. The prompt is appended as one argument. For providers with different command syntax, edit `~/.akshit-gem/config.json` and review both `agents` and `interactive_agents`. Verify the exact CLI syntax in that agent's official documentation.

## Skills / plugins

Built-in packs: `python-pro`, `web-builder`, `termux-android`, `git-review`, `security-audit` and `api-designer`.

```bash
agx plugin search
agx plugin install python-pro
agx plugin show python-pro
agx plugin import my-skill ~/skills/my-skill.md
agx plugin list
agx plugin remove my-skill
```

Packs are inert Markdown instruction files. Local imports are limited to UTF-8 Markdown files up to 128 KiB. They do not execute code or install packages. Use `agx run --skill NAME` to add a pack to one agent request. Project context is discovered from root-level `AGX.md`, `AGENTS.md`, `CLAUDE.md` and `GEMINI.md` files. See [plugin guide](docs/PLUGINS.md).

## Commands

| Command | Purpose |
|---|---|
| `agx` / `agx menu` | Command center |
| `agx setup` / `agx doctor` | Initialize / diagnose |
| `agx agents` / `agx agent list` | Detect configured agents |
| `agx agent configure NAME COMMAND [ARGS...]` | Configure an agent command |
| `agx agent default NAME` | Choose default agent |
| `agx project add/list/use/remove` | Manage workspaces |
| `agx project scan NAME` | Read-only file inventory |\n| `agx check [--project NAME] [--dry-run]` | Detect and run existing project tests (Python, Node.js, Go, Rust) |
| `agx plugin search/install/list/show/remove` | Manage built-in skills |
| `agx plugin import NAME FILE.md` | Import local Markdown instructions |
| `agx shell` | Launch default interactive agent |
| `agx run [--project NAME] [--skill NAME] "PROMPT"` | Run with project context and selected skills |
| `agx sessions list/show` | View local run history (not provider resume) |
| `agx mcp add/list/show/remove` | Manage local MCP server definitions |
| `agx mcp doctor` | Check MCP executable and required environment variables |
| `agx mcp export --format claude|gemini` | Merge MCP servers into a provider project config |
| `agx github login` | Connect GitHub through browser/device authorization |
| `agx github login --pat` | Connect with a hidden-prompt Personal Access Token |
| `agx github status/logout` | Verify or disconnect GitHub account |
| `agx git status` | Run Git in current workspace |
| `agx notes add/list/clear` | Manage local notes |
| `agx config show/edit/path` | Manage local configuration |

## Privacy and security

Local app data is stored in `~/.akshit-gem/` (or `AGX_HOME`). Session history stores prompts and run metadata in `sessions.jsonl`; it is kept on-device with restrictive file permissions. Avoid putting passwords, API keys or other secrets in prompts. ROOTXAKSHIT does not send project files to a ROOTXAKSHIT server. When launched, third-party agents may process prompts and files under their own service terms.

This CLI is not a sandbox. An agent can generally access files and commands available to the current Termux user. Use dedicated workspaces, review changes, keep backups and avoid unnecessary shared-storage permissions. ROOTXAKSHIT does not automatically use root or sudo.

Never commit provider API keys, tokens, passwords or private project data.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
agx --help
```

See [Termux guide](docs/ANDROID-TERMUX.md), [GitHub account guide](docs/GITHUB.md), [MCP guide](docs/MCP.md), [architecture](docs/ARCHITECTURE.md), [plugin guide](docs/PLUGINS.md), [contributing](CONTRIBUTING.md) and [security policy](SECURITY.md).

## Roadmap

- [x] Termux-first CLI foundation
- [x] Agent discovery and configurable command templates
- [x] Default-agent selection
- [x] Project registry, Git passthrough, notes and read-only project scan
- [x] Built-in skills and safe local Markdown imports
- [x] Project instruction discovery and explicit skill injection
- [x] Local agent run history\n- [x] Safe auto-detection and execution of existing project test suites
- [ ] Full-screen TUI and shell completion
- [ ] Remote plugin registry with signatures and trust controls
- [x] Local MCP stdio registry and Claude/Gemini project-config export
- [x] GitHub device login, PAT fallback, local credential storage and refresh
- [ ] MCP protocol inspector, per-tool permissions and remote HTTP transport
- [ ] Provider-native session resume and streaming adapters
- [ ] Workspace-scoped memory and diff review
- [ ] Optional remote VPS mode over SSH

## License

MIT. See [LICENSE](LICENSE).
