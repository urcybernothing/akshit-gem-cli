# ROOTXAKSHIT Architecture

## Product direction

ROOTXAKSHIT (command: `agx`) is an independent, cross-platform AI developer workstation. Android/Termux remains a first-class mobile target; Linux, macOS and Windows terminals are desktop targets. A native desktop GUI is a separate planned application layer, not part of the current alpha CLI.

| Capability | Current / planned direction |
|---|---|
| Coding agents | Configurable provider command adapters; Claude Code template included |
| Chat / approvals | Terminal prompts and explicit confirmations |
| Project workspaces | Named local project registry |
| Git client | Git passthrough in a selected workspace |
| Memory | Local notes first; workspace-scoped memory later |
| Skills | Inert Markdown packs; agent-context injection planned |
| MCP | Planned server registry with trust and permission review |
| Terminal | Native host terminal (Termux, PowerShell, Windows Terminal, Bash, Zsh) |
| Desktop | Planned GUI shell over shared core |
| Remote mode | Planned SSH-based VPS workflow |

## Runtime layers

1. CLI and terminal UX
2. Platform-aware paths, config and project registry
3. Provider command adapters
4. Structured streaming events (planned)
5. Workspace tools, diffs and approvals
6. Skills and MCP integration with explicit trust controls
7. Optional desktop GUI and SSH remote execution

## Design rules

- Keep the core Python package independent of a specific terminal or desktop UI.
- Use `pathlib` and argument arrays; do not build shell command strings from user input.
- Keep provider authentication inside the provider's official CLI or app.
- Do not silently elevate privileges or execute imported plugin code.
- Ask before destructive operations and make workspace boundaries visible.
- Test on Linux, Windows and macOS in CI as well as Android/Termux smoke tests.

The current release intentionally uses Python's standard library and delegates agent authentication to official provider CLIs.
