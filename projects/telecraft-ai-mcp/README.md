# TELECRAFT AI — Telegram Bot Builder MCP

Build and validate Telegram bot starter projects from ChatGPT, Claude, or any MCP-compatible client.

> **Personal-testing preview (v0.1.0).** This is not a production hosting platform. It creates project files, runs safe static checks, and can call the official Telegram Bot API using a token kept in the local server environment.

## What works in this preview

- MCP server over **stdio** (Claude Code / local MCP clients) and **Streamable HTTP** (remote MCP clients through a secure HTTPS tunnel or your own host).
- Validate the configured bot token with Telegram `getMe`.
- Send a test message when you explicitly provide a chat ID.
- Read pending updates for basic connectivity checks.
- Generate a Python `python-telegram-bot` starter project with optional welcome, inline buttons, admin commands, force-subscribe gate, SQLite storage, and broadcast scaffolding.
- Run safe static validation (Python syntax compilation; no generated code is executed).
- Create a ZIP of the generated project.

## Requirements

- Python 3.11+
- A Telegram bot token from [@BotFather](https://t.me/BotFather) for live Telegram checks.
- No VPS is required for local/stdio testing.
- Docker is **not** required in this preview.

## Install

```bash
cd projects/telecraft-ai-mcp
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows:
# .venv\\Scripts\\activate
pip install -e .
cp .env.example .env
```

Put your test bot token in the local `.env` file as `TELEGRAM_BOT_TOKEN=...`. Never paste it into chat, commit it, or add it to an MCP tool argument. The server reads it locally.

## Run locally over stdio

```bash
telecraft-mcp
```

Claude Code example (adjust the absolute path):

```bash
claude mcp add telecraft -- /absolute/path/to/.venv/bin/telecraft-mcp
```

For another local MCP client, use a stdio server with command `.venv/bin/telecraft-mcp` and working directory `projects/telecraft-ai-mcp`.

## Run as a remote MCP server (ChatGPT / remote clients)

Start the server:

```bash
telecraft-mcp --http
```

It listens on `http://127.0.0.1:8000/mcp`. For a temporary personal test, expose it using a trusted HTTPS tunnel such as Cloudflare Tunnel:

```bash
cloudflared tunnel --url http://localhost:8000
```

Use the HTTPS URL printed by the tunnel, with `/mcp` appended, in the MCP client's remote connector setup. Keep the tunnel private and stop it after testing. A public deployment needs proper authentication, TLS, rate limits, and secret management; this preview deliberately does not expose an unauthenticated public service.

## Available MCP tools

| Tool | Purpose |
|---|---|
| `telecraft_status` | Check local server capabilities and workspace |
| `telegram_get_me` | Verify the locally configured token with Telegram |
| `telegram_get_updates` | Read pending updates from the configured bot |
| `telegram_send_message` | Send a text test message to a supplied chat ID |
| `generate_bot_project` | Generate a starter bot project |
| `validate_bot_project` | Run safe Python syntax and project-structure checks |
| `package_bot_project` | Create a ZIP archive of a generated project |

## Important limits

- Telegram bots cannot message a user first; the user must start the bot or otherwise open a conversation.
- A successful `getMe` only proves the token works. It does not prove every generated feature works in a real Telegram chat.
- Force-subscribe checks require the bot to have suitable admin/member visibility in the target channel.
- Broadcast is scaffolding only; use it only for opted-in users, with Telegram rate limits and an unsubscribe path.
- No arbitrary shell command or generated Python execution is exposed as an MCP tool.
- The local token is never returned by tools. Rotate it with BotFather immediately if it is accidentally exposed.

## Tests

```bash
pip install -e ".[dev]"
pytest -q
```

## Project status

This repository is a personal test build. Do not publish it as a production service until authentication, per-user isolation, encrypted secret storage, abuse controls, and a real sandboxed execution service are implemented and reviewed.
