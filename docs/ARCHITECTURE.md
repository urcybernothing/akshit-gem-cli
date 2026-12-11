# ROOTXAKSHIT Architecture

## Product direction

ROOTXAKSHIT (command: `agx`) is an independent Android-first developer CLI inspired by publicly documented developer-workstation capabilities. It is not a source-code port of AntiGem and does not reuse its proprietary assets.

| Capability | CLI direction |
|---|---|
| Coding agents | Configurable provider command adapters |
| Chat / approvals | Terminal prompts and explicit confirmations |
| Project workspaces | Named local project registry |
| Git client | Git passthrough in a selected workspace |
| Memory | Local notes first; scoped memory later |
| MCP | Planned server registry with trust and permission review |
| Plugins / skills | Planned manifest-based plugin manager |
| Terminal | Native Termux shell |
| Remote mode | Planned SSH-based VPS workflow |

## Runtime layers

1. CLI and terminal UX
2. Config, project registry, local notes
3. Provider command adapters
4. Structured streaming events
5. Workspace tools and diff review
6. MCP / skills / plugin registry
7. Optional SSH remote execution

The current release intentionally uses Python's standard library and delegates agent authentication to official provider CLIs.
