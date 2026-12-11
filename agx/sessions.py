from __future__ import annotations

import json
import os
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any

from .config import HOME
from .errors import AgxError

SESSION_FILE = HOME / "sessions.jsonl"
MAX_SESSIONS = 200


def _read() -> list[dict[str, Any]]:
    if not SESSION_FILE.exists():
        return []
    try:
        lines = SESSION_FILE.read_text(encoding="utf-8").splitlines()
        result = []
        for line in lines[-MAX_SESSIONS:]:
            try:
                item = json.loads(line)
                if isinstance(item, dict):
                    result.append(item)
            except json.JSONDecodeError:
                continue
        return result
    except OSError as exc:
        raise AgxError(f"Cannot read session history {SESSION_FILE}: {exc}") from exc


def record(agent: str, project: str, prompt: str, skills: list[str], exit_code: int) -> str:
    """Persist a local run record. Prompts are stored locally; callers should avoid secrets."""
    items = _read()
    session_id = uuid.uuid4().hex[:10]
    items.append({
        "id": session_id,
        "created": datetime.now().astimezone().isoformat(timespec="seconds"),
        "agent": agent,
        "project": project,
        "prompt": prompt,
        "skills": skills,
        "exit_code": int(exit_code),
    })
    SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = SESSION_FILE.with_suffix(".tmp")
    try:
        temporary.write_text(
            "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in items[-MAX_SESSIONS:]),
            encoding="utf-8",
        )
        os.chmod(temporary, 0o600)
        temporary.replace(SESSION_FILE)
        os.chmod(SESSION_FILE, 0o600)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise AgxError(f"Cannot save session history {SESSION_FILE}: {exc}") from exc
    return session_id


def list_sessions(limit: int = 20) -> list[dict[str, Any]]:
    return list(reversed(_read()[-max(1, min(limit, MAX_SESSIONS)):]))


def get(session_id: str) -> dict[str, Any]:
    for item in _read():
        if item.get("id") == session_id:
            return item
    raise AgxError(f"Session '{session_id}' not found.")
