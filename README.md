# AKSHIT GEM CLI

**Your Android. Your Terminal. Your AI Army.**

An Android-first, Termux-native AI developer workstation. A polished CLI that orchestrates coding agents installed by the user, manages project workspaces, keeps local notes, and provides safe developer utilities.

> Independent community project. Not affiliated with or endorsed by AntiGem, Google, Anthropic, OpenAI, or any agent provider. This project does not bundle or redistribute third-party agent binaries.

## Status

Early public foundation — **v0.1.0**. Core CLI and project utilities are being built first. Provider adapters, MCP, plugins, memory, and remote execution are staged roadmap items; do not assume every roadmap feature is implemented.

## Highlights

- Native Android / Termux workflow; no root required.
- Agent discovery and configurable command adapters.
- Interactive agent launch and one-shot prompt execution.
- Named project workspaces and Git passthrough.
- Local project notes and diagnostics.
- Explicit confirmation before one-shot agent runs.
- Standard-library-first Python implementation.

## Install on Android

Install [Termux](https://github.com/termux/termux-app) from its official source, then:

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/urcybernothing/akshit-gem-cli.git
cd akshit-gem-cli
python -m pip install .
agx setup
agx doctor
```

If the `agx` command is not on PATH, use `python -m agx` from the repository directory.

## First run

```bash
agx                         # command dashboard
agx doctor                  # environment diagnostics
agx agents                  # detect installed agents
agx project add demo ~/projects/demo
agx project list
agx shell --agent opencode --project demo
agx run --agent opencode --project demo "Explain this project and suggest tests"
agx git --project demo status
agx notes add "Review the API error handling"
agx notes list
```

Agent CLIs are separate products. Install and authenticate them using their official documentation. Their command flags and Android compatibility can change; configure templates to match the version installed on your device.

## Configuration

`agx config edit` opens `~/.akshit-gem/config.json`. The config supports command templates as JSON argument arrays. Example:

```json
{
  "default_agent": "opencode",
  "confirm_agent_runs": true,
  "agents": {
    "claude": ["claude", "-p", "{prompt}"],
    "codex": ["codex", "exec", "{prompt}"],
    "opencode": ["opencode", "run", "{prompt}"]
  },
  "interactive_agents": {
    "claude": ["claude"],
    "codex": ["codex"],
    "opencode": ["opencode"]
  }
}
```

The `{prompt}` token is passed as one argument, not interpolated through a shell. Never commit API keys, tokens, or personal credentials.

## Safety notes

This CLI is **not a sandbox**. A coding agent launched by it can generally access files and commands available to the current Termux user. Use a dedicated workspace, review diffs, keep backups, and do not grant broad storage access unnecessarily. The CLI never adds automatic root or sudo privileges and does not silently approve agent actions.

## Development

```bash
python -m unittest discover -s tests -v
python -m agx --help
```

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Roadmap

- [x] Termux-first CLI foundation
- [x] Agent discovery and configurable launch templates
- [x] Project registry, Git passthrough, local notes
- [x] Explicit confirmation for one-shot agent tasks
- [ ] Better interactive terminal dashboard and completion
- [ ] Structured streaming adapters per provider
- [ ] Session history and workspace-scoped memory
- [ ] MCP server registry and permission review
- [ ] Plugin / skills manager with manifest validation
- [ ] Diff review and safe file-operation layer
- [ ] Optional remote VPS mode over SSH
- [ ] CI matrix and Android / Termux integration tests

## License

MIT. See [LICENSE](LICENSE).
