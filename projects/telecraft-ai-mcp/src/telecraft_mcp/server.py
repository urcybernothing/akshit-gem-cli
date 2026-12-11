from __future__ import annotations

import argparse
import os
import re
import shutil
import zipfile
from pathlib import Path
from typing import Any

import httpx
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

load_dotenv()

APP_ROOT = Path(__file__).resolve().parents[2]
WORKSPACE = Path(os.getenv("TELECRAFT_WORKSPACE", str(APP_ROOT / "workspace"))).expanduser().resolve()
BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
API_BASE = "https://api.telegram.org"
mcp = FastMCP(
    "TELECRAFT AI — Telegram Bot Builder",
    host=os.getenv("TELECRAFT_HOST", "127.0.0.1"),
    port=int(os.getenv("TELECRAFT_PORT", "8000")),
)

FEATURES = {"welcome", "inline_buttons", "admin_commands", "force_subscribe", "sqlite", "broadcast"}
SLUG_RE = re.compile(r"^[a-z][a-z0-9_-]{1,40}$")


def _project_dir(name: str) -> Path:
    if not SLUG_RE.fullmatch(name):
        raise ValueError("Project name must be 2-41 lowercase letters, digits, '_' or '-', and start with a letter.")
    WORKSPACE.mkdir(parents=True, exist_ok=True)
    target = (WORKSPACE / name).resolve()
    if target.parent != WORKSPACE:
        raise ValueError("Invalid project path.")
    return target


async def _telegram(method: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    if not BOT_TOKEN:
        raise ValueError("No local bot token configured. Set TELEGRAM_BOT_TOKEN in the server's .env file and restart it.")
    timeout = httpx.Timeout(15.0, connect=8.0)
    async with httpx.AsyncClient(timeout=timeout) as client:
        response = await client.post(f"{API_BASE}/bot{BOT_TOKEN}/{method}", json=payload or {})
        response.raise_for_status()
        data = response.json()
    if not data.get("ok"):
        description = str(data.get("description", "Telegram API request failed"))[:300]
        raise RuntimeError(f"Telegram API error: {description}")
    return data


def _starter_files(name: str, features: set[str]) -> dict[str, str]:
    feature_flags = {feature: feature in features for feature in FEATURES}
    main = '''import os
import logging
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import Application, CommandHandler, ContextTypes, CallbackQueryHandler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger(__name__)
TOKEN = os.environ["BOT_TOKEN"]
ADMIN_IDS = {int(value) for value in os.getenv("ADMIN_IDS", "").split(",") if value.strip().isdigit()}
REQUIRED_CHANNEL = os.getenv("REQUIRED_CHANNEL", "")  # e.g. @yourchannel


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    user = update.effective_user
    if REQUIRED_CHANNEL:
        try:
            member = await context.bot.get_chat_member(REQUIRED_CHANNEL, user.id)
            if member.status not in ("member", "administrator", "creator"):
                await update.effective_message.reply_text(f"Please join {REQUIRED_CHANNEL}, then send /start again.")
                return
        except Exception:
            log.exception("Could not verify channel membership")
            await update.effective_message.reply_text("Membership check is temporarily unavailable. Please try later.")
            return
    keyboard = [[InlineKeyboardButton("Open Help", callback_data="help")]]
    await update.effective_message.reply_text(
        f"Welcome, {user.first_name}! Your bot is online.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text("Commands: /start, /help, /id" + (", /admin" if ADMIN_IDS else ""))


async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.effective_message.reply_text(f"Your Telegram user ID: {update.effective_user.id}")


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()
    if query.data == "help":
        await query.edit_message_text("Welcome! Use /help to see available commands.")


async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.effective_user.id not in ADMIN_IDS:
        await update.effective_message.reply_text("Not authorized.")
        return
    await update.effective_message.reply_text("Admin panel is ready. Add your approved admin actions here.")


def main() -> None:
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("id", id_command))
    app.add_handler(CallbackQueryHandler(button_handler))
    if ADMIN_IDS:
        app.add_handler(CommandHandler("admin", admin_command))
    log.info("Bot application initialized. Start polling.")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
'''
    if not feature_flags["force_subscribe"]:
        main = main.replace('''    if REQUIRED_CHANNEL:
        try:
            member = await context.bot.get_chat_member(REQUIRED_CHANNEL, user.id)
            if member.status not in ("member", "administrator", "creator"):
                await update.effective_message.reply_text(f"Please join {REQUIRED_CHANNEL}, then send /start again.")
                return
        except Exception:
            log.exception("Could not verify channel membership")
            await update.effective_message.reply_text("Membership check is temporarily unavailable. Please try later.")
            return
''', "")
    if not feature_flags["inline_buttons"]:
        main = main.replace('''    keyboard = [[InlineKeyboardButton("Open Help", callback_data="help")]]
    await update.effective_message.reply_text(
        f"Welcome, {user.first_name}! Your bot is online.",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )''', '''    await update.effective_message.reply_text(f"Welcome, {user.first_name}! Your bot is online.")''')
        main = main.replace('    app.add_handler(CallbackQueryHandler(button_handler))\n', "")
    if not feature_flags["admin_commands"]:
        main = main.replace('    if ADMIN_IDS:\n        app.add_handler(CommandHandler("admin", admin_command))\n', "")
    if not feature_flags["welcome"]:
        main = main.replace('f"Welcome, {user.first_name}! Your bot is online."', '"Your bot is online."')
    if not feature_flags["broadcast"]:
        main = main.replace('    log.info("Bot application initialized. Start polling.")', '    log.info("Bot application initialized. Start polling.")')
    files = {
        "bot.py": main,
        "requirements.txt": "python-telegram-bot>=21.0,<23\n",
        ".env.example": "BOT_TOKEN=\nADMIN_IDS=\nREQUIRED_CHANNEL=\n",
        ".gitignore": ".env\n.venv/\n__pycache__/\n*.pyc\n",
        "README.md": f"""# {name}

Generated by TELECRAFT AI.

## Setup

1. Install Python 3.11 or newer.
2. Create a virtual environment: `python -m venv .venv`
3. Activate it and install: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and fill in your own values.
5. Run: `python bot.py`

Never commit `.env` or share your bot token. Start a chat with your bot before testing messages. For force-subscribe, add the bot as an administrator in the required channel.

## Selected features

{chr(10).join("- " + key + ": " + ("enabled" if value else "disabled") for key, value in feature_flags.items())}

Broadcast is not implemented in this starter: implement only for users who explicitly opted in, with rate limiting and an unsubscribe command. SQLite persistence is not yet wired into this starter.
""",
    }
    if feature_flags["sqlite"]:
        files["storage.py"] = '''import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).with_name("bot.sqlite3")

def init_db() -> None:
    with sqlite3.connect(DB_PATH) as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            first_seen TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        db.commit()
'''
    return files


@mcp.tool()
def telecraft_status() -> dict[str, Any]:
    """Show local TELECRAFT server status without revealing secrets."""
    return {
        "name": "TELECRAFT AI",
        "version": "0.1.0",
        "telegram_token_configured": bool(BOT_TOKEN),
        "workspace": str(WORKSPACE),
        "supported_frameworks": ["python-telegram-bot"],
        "available_features": sorted(FEATURES),
        "execution_policy": "Generated code is never executed by this server.",
    }


@mcp.tool()
async def telegram_get_me() -> dict[str, Any]:
    """Verify the bot token configured locally in .env and return the bot's public identity."""
    data = await _telegram("getMe")
    result = data["result"]
    return {key: result.get(key) for key in ("id", "is_bot", "first_name", "username", "can_join_groups", "can_read_all_group_messages", "supports_inline_queries")}


@mcp.tool()
async def telegram_get_updates(limit: int = 10) -> list[dict[str, Any]]:
    """Fetch up to 10 pending updates for connectivity testing. This consumes updates from Telegram's queue."""
    if not 1 <= limit <= 10:
        raise ValueError("limit must be between 1 and 10")
    data = await _telegram("getUpdates", {"limit": limit, "timeout": 0})
    safe_updates = []
    for item in data.get("result", []):
        message = item.get("message") or item.get("edited_message") or item.get("channel_post") or {}
        chat = message.get("chat") or {}
        safe_updates.append({
            "update_id": item.get("update_id"),
            "message_id": message.get("message_id"),
            "text": message.get("text", "")[:500],
            "chat_id": chat.get("id"),
            "chat_type": chat.get("type"),
            "username": (message.get("from") or {}).get("username"),
        })
    return safe_updates


@mcp.tool()
async def telegram_send_message(chat_id: str, text: str) -> dict[str, Any]:
    """Send a plain-text test message using the locally configured bot. The caller must supply a chat ID."""
    if not text.strip() or len(text) > 4000:
        raise ValueError("Message must contain 1-4000 characters.")
    data = await _telegram("sendMessage", {"chat_id": chat_id, "text": text})
    message = data["result"]
    return {"ok": True, "message_id": message.get("message_id"), "chat_id": (message.get("chat") or {}).get("id")}


@mcp.tool()
def generate_bot_project(project_name: str, features: list[str] | None = None) -> dict[str, Any]:
    """Generate a Python Telegram bot starter project in the configured workspace; does not execute the generated code."""
    target = _project_dir(project_name)
    if target.exists():
        raise ValueError("That project directory already exists. Choose another name; existing files are never overwritten.")
    selected = set(features or [])
    unknown = selected - FEATURES
    if unknown:
        raise ValueError(f"Unknown features: {', '.join(sorted(unknown))}. Available: {', '.join(sorted(FEATURES))}")
    target.mkdir(parents=True)
    files = _starter_files(project_name, selected)
    for relative, content in files.items():
        path = target / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return {"created": True, "project_name": project_name, "path": str(target), "files": sorted(files), "features": sorted(selected), "next_step": "Call validate_bot_project, then package_bot_project."}


@mcp.tool()
def validate_bot_project(project_name: str) -> dict[str, Any]:
    """Safely validate generated project structure and Python syntax. Does not run generated code or install its dependencies."""
    target = _project_dir(project_name)
    if not target.is_dir():
        raise ValueError("Project not found in workspace.")
    required = ["bot.py", "requirements.txt", ".env.example", "README.md"]
    missing = [name for name in required if not (target / name).is_file()]
    syntax_errors = []
    for source in target.rglob("*.py"):
        try:
            compile(source.read_text(encoding="utf-8"), str(source), "exec")
        except (SyntaxError, UnicodeDecodeError) as exc:
            syntax_errors.append({"file": str(source.relative_to(target)), "error": str(exc)})
    return {"project_name": project_name, "passed": not missing and not syntax_errors, "missing_files": missing, "syntax_errors": syntax_errors, "executed_generated_code": False, "note": "Static checks only; live Telegram behavior still needs a real test chat."}


@mcp.tool()
def package_bot_project(project_name: str) -> dict[str, Any]:
    """Create a ZIP archive of a generated project. Local .env files are excluded."""
    target = _project_dir(project_name)
    if not target.is_dir():
        raise ValueError("Project not found in workspace.")
    archive = WORKSPACE / f"{project_name}.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as zf:
        for path in target.rglob("*"):
            if path.is_file() and path.name != ".env" and ".venv" not in path.parts and "__pycache__" not in path.parts:
                zf.write(path, path.relative_to(WORKSPACE))
    return {"created": True, "archive": str(archive), "size_bytes": archive.stat().st_size, "secrets_excluded": True}


def main() -> None:
    parser = argparse.ArgumentParser(description="TELECRAFT AI MCP server")
    parser.add_argument("--http", action="store_true", help="Run Streamable HTTP transport instead of stdio")
    args = parser.parse_args()
    if args.http:
        mcp.run(transport="streamable-http")
    else:
        mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
