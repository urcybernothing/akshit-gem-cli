# ROOTXAKSHIT plugin and skills packs

ROOTXAKSHIT v0.3 provides a small local catalog of instruction packs. A pack adds a `SKILL.md` file that you can give to a coding agent as project guidance. Packs do **not** run Python, shell scripts, install dependencies, or receive API keys.

## Commands

```bash
agx plugin search
agx plugin install python-pro
agx plugin list
agx plugin show python-pro
agx plugin remove python-pro
```

Available built-in packs: `python-pro`, `web-builder`, `termux-android`, `git-review`, `security-audit`, and `api-designer`.

Installed packs live under `~/.akshit-gem/plugins/`. Each pack contains a `plugin.json` manifest and a `SKILL.md` instruction file. You can open the skill file and paste its instructions into your chosen AI agent.

## Security model

The initial catalog is bundled with ROOTXAKSHIT. Installing a pack copies text files only. ROOTXAKSHIT does not execute plugin code or run install hooks. This is intentionally safer for a public, beginner-friendly release. Third-party executable plugins, remote registries, MCP servers and permission-scoped integrations are future work and must have an explicit trust and approval model before release.

Never put API keys, passwords or tokens in a skill file or public repository.
