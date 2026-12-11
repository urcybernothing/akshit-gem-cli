# ROOTXAKSHIT — Cross-platform AI Developer Workstation

**ROOTXAKSHIT | One workspace. Multiple AI agents.**

ROOTXAKSHIT (command: `agx`) is an open-source developer workstation CLI for Android/Termux, Linux, macOS and Windows. It manages coding-agent commands, project workspaces, Git, local notes and reusable Markdown skill packs.

It is an independent open-source project—not affiliated with Anthropic, Google, OpenAI, DeepSeek or any AI provider. Third-party agent applications and accounts are configured separately by the user.

[![CI](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

## Project status

Current development build: **v0.3.0-alpha.1**. The current release is a cross-platform CLI foundation. It does not yet include a native graphical desktop app, remote plugin marketplace, executable plugins, MCP server manager, full-screen TUI, streaming adapters or remote VPS control.

## Supported environments

- Android ARM64 with Termux (primary mobile target; no root required).
- Linux and macOS terminals.
- Windows PowerShell and Windows Terminal.
- Python 3.10 or newer; no mandatory third-party Python runtime dependencies.

See [platform setup and Claude Code integration](docs/PLATFORMS.md).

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

## Install on Linux / macOS

```bash
python3 -m pip install --user git+https://github.com/urcybernothing/akshit-gem-cli.git
agx setup
agx doctor
```

## Install on Windows

Use PowerShell:

```powershell
py -m pip install --user git+https://github.com/urcybernothing/akshit-gem-cli.git
agx setup
agx doctor
```

If PowerShell cannot find `agx`, add Python's user Scripts directory to PATH or install inside an activated virtual environment.

## Quick start

```bash
mkdir -p ~/projects/demo
agx project add demo ~/projects/demo
agx project scan demo
agx plugin search
agx plugin install termux-android
agx plugin list
agx agent default claude
agx shell
agx run "Review this project and suggest tests"
agx git status
agx notes add "Review API error handling"
agx notes list
```

On Windows, create the project directory with PowerShell's `New-Item -ItemType Directory -Force .\projects\demo` and register its path with `agx project add demo .\projects\demo`.

## Claude Code integration

ROOTXAKSHIT already includes a Claude Code command template: `claude -p "{prompt}"` for one-shot prompts and `claude` for interactive sessions. Install Claude Code from Anthropic's official instructions and complete its own sign-in first. Then:

```bash
agx agent default claude
agx doctor
agx shell
agx run "Explain this repository and identify the highest-priority bug"
```

ROOTXAKSHIT launches the installed `claude` executable; it does not bundle Claude, bypass its authentication, or store Anthropic credentials. Claude Code's own permission prompts and account terms still apply. On Android/Termux, check official platform support and ARM64 compatibility before expecting the native CLI to run; Claude's documented native install targets desktop operating systems. See [official Claude Code docs](https://code.claude.com/docs/en/overview).

## Configure another AI agent

```bash
agx agent configure myagent my-agent-cli --model fast
agx agent default myagent
agx doctor
agx shell
```

The configure command stores an argument list, not a shell command string. ROOTXAKSHIT invokes processes without a shell. Verify the exact CLI syntax in the agent's official documentation.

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

Packs are inert Markdown instruction files. They do not execute code or install packages. Instructions can influence an AI agent when supplied, so review packs before use. See [plugin guide](docs/PLUGINS.md).

## Commands

| Command | Purpose |
|---|---|
| `agx` / `agx menu` | Command center |
| `agx setup` / `agx doctor` | Initialize / diagnose |
| `agx agents` / `agx agent list` | Detect configured AI agents |
| `agx agent configure NAME COMMAND [ARGS...]` | Configure an agent command |
| `agx agent default NAME` | Choose default agent |
| `agx project add/list/use/remove` | Manage workspaces |
| `agx project scan NAME` | Read-only file inventory |
| `agx plugin search/install/list/show/remove` | Manage built-in skills |
| `agx plugin import NAME FILE.md` | Import local Markdown instructions |
| `agx shell` | Launch default interactive agent |
| `agx run "PROMPT"` | Run a confirmed one-shot prompt |
| `agx git status` | Run Git in current workspace |
| `agx notes add/list/clear` | Manage local notes |
| `agx config show/edit/path` | Manage local configuration |

## Privacy and security

Local app data is stored in `~/.akshit-gem/` (or `AGX_HOME`). ROOTXAKSHIT does not send project files to a ROOTXAKSHIT server. When launched, third-party agents may process prompts and files under their own service terms.

This CLI is not a sandbox. An agent can generally access files and commands available to the current user. Use dedicated workspaces, review changes, keep backups and avoid unnecessary shared-storage permissions. ROOTXAKSHIT does not automatically use root or sudo. Never commit provider API keys, tokens, passwords or private project data.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
agx --help
```

See [platform guide](docs/PLATFORMS.md), [Termux guide](docs/ANDROID-TERMUX.md), [architecture](docs/ARCHITECTURE.md), [plugin guide](docs/PLUGINS.md), [contributing](CONTRIBUTING.md) and [security policy](SECURITY.md).

## Roadmap

- [x] Android/Termux CLI foundation
- [x] Cross-platform Python CLI packaging foundation
- [x] Agent discovery, command templates and default-agent selection
- [x] Claude Code command adapter template
- [x] Project registry, Git passthrough, notes and read-only project scan
- [x] Built-in skills and safe local Markdown imports
- [ ] Full-screen TUI and shell completion
- [ ] Native desktop GUI for Windows, macOS and Linux
- [ ] Remote plugin registry with signatures and trust controls
- [ ] MCP server registry and permission-scoped integrations
- [ ] Persistent agent sessions and streaming adapters
- [ ] Workspace-scoped memory and diff review
- [ ] Optional remote VPS mode over SSH

## License

MIT. See [LICENSE](LICENSE).
