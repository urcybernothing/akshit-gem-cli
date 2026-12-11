# ROOTXAKSHIT — Android AI Developer CLI for Termux

**ROOTXAKSHIT | Your Android. Your Terminal. Your AI Workflow.**

ROOTXAKSHIT (command: `agx`) is an Android-first, Termux-compatible developer workstation CLI for managing coding-agent CLIs, project workspaces, Git commands, local notes and reusable AI skills packs.

It is an independent open-source project—not affiliated with AntiGem, Google, Anthropic, OpenAI, DeepSeek or any AI provider. Third-party agent applications and accounts are configured separately by the user.

[![CI](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/urcybernothing/akshit-gem-cli/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](https://www.python.org/)

## Project status

Current release: **v0.3.0-alpha**. Includes the CLI foundation, agent command discovery, project registry, Git passthrough, local notes and a safe built-in skills-pack manager. Full-screen TUI, remote plugin registries, executable third-party plugins, MCP server management, streaming adapters and remote VPS control are not implemented yet.

## Features

- Designed for Android + Termux; no root required.
- Detect configured AI agent commands and explain missing executables.
- Launch installed interactive agent CLIs or run one-shot prompts.
- Save and switch named project workspaces.
- Run Git commands in a selected workspace.
- Keep local notes on-device.
- Browse, install, inspect and remove built-in AI skills packs.
- No mandatory third-party Python dependencies.
- Confirmation before one-shot agent execution.

## Install on Android / Termux

Install Termux from its official source, open it, then run:

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/urcybernothing/akshit-gem-cli.git
cd akshit-gem-cli
python -m pip install --upgrade .
agx setup
agx doctor
```

Start the command center with `agx`.

## Quick start

```bash
agx doctor
agx agents
mkdir -p ~/projects/demo
agx project add demo ~/projects/demo
agx project list
agx plugin search
agx plugin install termux-android
agx plugin list
agx plugin show termux-android
agx shell --agent opencode --project demo
agx run --agent opencode --project demo "Review this code and suggest tests"
agx git --project demo status
agx notes add "Review API error handling"
agx notes list
```

## Skills / plugins

ROOTXAKSHIT includes a small catalog of reusable instruction packs:

| Pack | Purpose |
|---|---|
| `python-pro` | Python debugging, testing and packaging |
| `web-builder` | Responsive full-stack web development |
| `termux-android` | Android, Termux and ARM compatibility |
| `git-review` | Diff review and safe Git workflows |
| `security-audit` | Application security review |
| `api-designer` | REST API design and contracts |

```bash
agx plugin search
agx plugin install python-pro
agx plugin list
agx plugin show python-pro
agx plugin remove python-pro
```

Packs are stored in `~/.akshit-gem/plugins/`. They contain a manifest and a `SKILL.md` text file. They do not execute code, install packages, run hooks or access API keys. See [plugin guide](docs/PLUGINS.md).

## AI agent setup

ROOTXAKSHIT does not bundle agent applications. Install your preferred agent from its official documentation, authenticate with that provider, and ensure its executable is available on Termux PATH. Then run `agx doctor`.

Default command templates live in `~/.akshit-gem/config.json` and can be edited with `agx config edit`. API keys belong in the provider's supported authentication flow or environment—not in this public repository or skill packs.

## Commands

| Command | Purpose |
|---|---|
| `agx` | Command center |
| `agx setup` / `agx doctor` | Initialize / diagnose |
| `agx agents` | Check agent executables |
| `agx plugin search` | Browse skills catalog |
| `agx plugin install NAME` | Install a built-in skill pack |
| `agx plugin list` | List installed packs |
| `agx plugin show NAME` | Display skill instructions |
| `agx plugin remove NAME` | Remove a pack |
| `agx project add NAME PATH` | Register a workspace |
| `agx project list/use/remove` | Manage workspaces |
| `agx shell --agent NAME` | Launch an interactive agent |
| `agx run --agent NAME "PROMPT"` | Run a confirmed one-shot task |
| `agx git status` | Run Git in current workspace |
| `agx notes add/list/clear` | Manage local notes |
| `agx config show/edit/path` | Manage local configuration |

## Privacy and security

Local app data is stored in `~/.akshit-gem/` (or `AGX_HOME`). ROOTXAKSHIT does not send project files to a ROOTXAKSHIT server. When launched, third-party agents may process prompts and files under their own service terms.

This CLI is not a sandbox. An agent can generally access files and commands available to the current Termux user. Use dedicated workspaces, review changes, keep backups and avoid unnecessary shared-storage permissions. ROOTXAKSHIT does not automatically use root or sudo.

Never commit provider API keys, tokens, passwords or private project data.

## Development

```bash
python -m pip install -e .
python -m unittest discover -s tests -v
agx --help
```

See [Termux guide](docs/ANDROID-TERMUX.md), [architecture](docs/ARCHITECTURE.md), [plugin guide](docs/PLUGINS.md), [contributing](CONTRIBUTING.md) and [security policy](SECURITY.md).

## Roadmap

- [x] Termux-first CLI foundation
- [x] Agent discovery and configurable launch templates
- [x] Project registry, Git passthrough and local notes
- [x] Safe local instruction-pack plugin manager
- [ ] Interactive full-screen TUI and shell completion
- [ ] Remote plugin registry with signatures and trust controls
- [ ] MCP server registry and permission-scoped integrations
- [ ] Persistent agent sessions and streaming adapters
- [ ] Workspace-scoped memory and diff review
- [ ] Optional remote VPS mode over SSH

## License

MIT. See [LICENSE](LICENSE).
