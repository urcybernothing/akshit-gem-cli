# ROOTXAKSHIT plugin and skills packs

ROOTXAKSHIT supports reusable instruction packs stored locally as Markdown. These packs give your chosen AI coding agent extra project guidance.

## Built-in packs

```bash
agx plugin search
agx plugin install python-pro
agx plugin list
agx plugin show python-pro
agx plugin remove python-pro
```

## Import your own pack

Create a UTF-8 Markdown file, for example `my-skill.md`, then import it:

```bash
mkdir -p ~/skills
nano ~/skills/my-skill.md
agx plugin import my-skill ~/skills/my-skill.md
agx plugin list
agx plugin show my-skill
```

Imports accept only local `.md` or `.markdown` files up to 128 KiB. They are stored as text in `~/.akshit-gem/plugins/`. Review instructions before sharing them with an AI agent.

## Security model

Skill packs are inert Markdown. ROOTXAKSHIT does not execute plugin code, run install hooks, install dependencies, or grant access to API keys. Imported instructions can still influence an AI agent when you provide them to it, so only use packs from sources you trust. Remote marketplaces, executable extensions and MCP server management are not part of this release.

Never put API keys, passwords or tokens in a skill file or public repository.
