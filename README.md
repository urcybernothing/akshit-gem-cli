# ROOTXAKSHIT — Android AI Developer CLI for Termux

**ROOTXAKSHIT | Your Android. Your Terminal. Your AI Workflow.**

ROOTXAKSHIT (command: `agx`) is an Android-first, Termux-compatible developer command-line toolkit for managing coding-agent CLIs, project workspaces, Git commands, local notes, and developer diagnostics from one terminal.

If you are searching for an **AI coding CLI for Android**, **AI agent manager for Termux**, **Android developer terminal**, or a lightweight **multi-agent coding assistant launcher**, ROOTXAKSHIT is an independent open-source starting point.

> Independent community project. Not affiliated with or endorsed by AntiGem, Google, Anthropic, OpenAI, or any AI provider. Third-party agent tools are installed and authenticated separately by the user.

[![CI](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)
[![Platform](https://img.shields.io/badge/Platform-Android%20%7C%20Termux-green.svg)](docs/ANDROID-TERMUX.md)

## Project status

Public development project. Current release: **v0.2.0**. The core CLI, diagnostics, configurable command templates, project registry, Git passthrough, and local notes are implemented. MCP orchestration, plugin management, persistent agent sessions, streaming provider adapters, and remote VPS management are not implemented yet.

## Features

- Android and Termux-first workflow; no root permission required.
- Detect configured AI coding-agent commands and report missing executables clearly.
- Launch interactive agent CLIs or run a one-shot prompt.
- Save named project workspaces and switch between them.
- Run Git commands inside a selected workspace.
- Keep simple notes locally on the device.
- Inspect and edit JSON configuration.
- Confirmation before one-shot agent execution.
- Python standard-library-first runtime with no mandatory third-party dependencies.

## Install ROOTXAKSHIT on Android / Termux

Install Termux from its official source, open it, and run:

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/urcybernothing/akshit-gem-cli.git
cd akshit-gem-cli
python -m pip install --upgrade .
agx setup
agx doctor
```

Start the command center:

```bash
agx
```

## Quick start

```bash
agx doctor
agx agents
mkdir -p ~/projects/demo
agx project add demo ~/projects/demo
agx project list
agx shell --agent opencode --project demo
agx run --agent opencode --project demo "Review this code and suggest tests"
agx git --project demo status
agx notes add "Review API error handling"
agx notes list
```

## AI agent setup

ROOTXAKSHIT does not bundle external agent applications. Install your preferred agent using its official documentation and confirm that its executable is available in Termux PATH. Then run:

```bash
agx doctor
agx config edit
```

Default command templates are stored in `~/.akshit-gem/config.json`. They can be customized to match the CLI version installed on your device. Example:

```json
{
  "default_agent": "opencode",
  "confirm_agent_runs": true,
  "agents": {
    "opencode": ["opencode", "run", "{prompt}"],
    "claude": ["claude", "-p", "{prompt}"],
    "codex": ["codex", "exec", "{prompt}"]
  },
  "interactive_agents": {
    "opencode": ["opencode"],
    "claude": ["claude"],
    "codex": ["codex"]
  }
}
```

The `{prompt}` placeholder is passed as a single process argument; it is not evaluated by a shell. Never store API keys or tokens in a public repository.

## Commands

| Command | Purpose |
|---|---|
| `agx` | ROOTXAKSHIT command center |
| `agx setup` | Initialize local configuration |
| `agx doctor` | Check system tools and agent commands |
| `agx agents` | List configured agent availability |
| `agx project add NAME PATH` | Register a workspace |
| `agx project list` | List workspaces |
| `agx project use NAME` | Print workspace path |
| `agx project remove NAME` | Remove a workspace shortcut |
| `agx shell --agent NAME` | Launch an interactive agent |
| `agx run --agent NAME "PROMPT"` | Run a confirmed one-shot task |
| `agx git status` | Run Git in the current workspace |
| `agx notes add "TEXT"` | Save a local note |
| `agx config show` | Display local settings |

## Data and privacy

Local application data is stored in `~/.akshit-gem/` (or the directory selected with `AGX_HOME`). ROOTXAKSHIT does not send project files to a ROOTXAKSHIT server. When you launch a third-party agent, that agent may process prompts and files according to its own service, account, and privacy terms.

**Important:** this CLI is not a security sandbox. A launched coding agent can generally access files and commands available to the current Termux user. Use a dedicated workspace, review changes, keep backups, and avoid granting unnecessary Android shared-storage access. ROOTXAKSHIT does not automatically use root or sudo.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
agx --help
```

Read [Android / Termux setup](docs/ANDROID-TERMUX.md), [architecture](docs/ARCHITECTURE.md), [GitHub discovery and SEO metadata](docs/SEO-GITHUB.md), [contributing](CONTRIBUTING.md), and [security policy](SECURITY.md).

## Roadmap

- [x] Termux-first CLI foundation
- [x] Agent command discovery and configurable launch templates
- [x] Project registry, Git passthrough, and local notes
- [x] Confirmation before one-shot agent runs
- [x] Clearer agent availability diagnostics and ROOTXAKSHIT branding
- [ ] Interactive full-screen TUI and shell completion
- [ ] Structured streaming adapters and session history
- [ ] Workspace-scoped memory and diff review
- [ ] MCP server registry and plugin / skills manager
- [ ] Optional remote VPS mode over SSH

## Search keywords

ROOTXAKSHIT, Android AI CLI, Termux AI coding assistant, Android developer tools, AI agent manager, multi-agent CLI, Python terminal toolkit, coding agent launcher, Android command line developer environment.

## License

MIT. See [LICENSE](LICENSE).
