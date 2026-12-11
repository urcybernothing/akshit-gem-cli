from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from .errors import ConfigError

HOME = Path(os.environ.get("AGX_HOME", Path.home() / ".akshit-gem")).expanduser()
CONFIG = HOME / "config.json"
PROJECTS = HOME / "projects.json"
NOTES = HOME / "notes.json"

DEFAULT: dict[str, Any] = {
    "default_agent": "opencode",
    "confirm_agent_runs": True,
    "agents": {
        "antigravity": ["agy", "{prompt}"],
        "claude": ["claude", "-p", "{prompt}"],
        "codex": ["codex", "exec", "{prompt}"],
        "opencode": ["opencode", "run", "{prompt}"],
        "deepseek": ["dsh", "{prompt}"],
    },
    "interactive_agents": {
        "antigravity": ["agy"],
        "claude": ["claude"],
        "codex": ["codex"],
        "opencode": ["opencode"],
        "deepseek": ["dsh"],
    },
}


def ensure_home() -> None:
    try:
        HOME.mkdir(parents=True, exist_ok=True)
        for path, data in ((CONFIG, DEFAULT), (PROJECTS, {}), (NOTES, [])):
            if not path.exists():
                atomic_write(path, data)
    except OSError as exc:
        raise ConfigError(f"Cannot initialize data directory {HOME}: {exc}") from exc


def atomic_write(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(path.name + ".tmp")
    try:
        tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        tmp.replace(path)
    except OSError:
        try:
            tmp.unlink(missing_ok=True)
        except OSError:
            pass
        raise


def load(path: Path, fallback: Any) -> Any:
    ensure_home()
    if not path.exists():
        return fallback
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise ConfigError(f"Invalid JSON in {path} at line {exc.lineno}, column {exc.colno}. Fix or back up this file.") from exc
    except OSError as exc:
        raise ConfigError(f"Cannot read {path}: {exc}") from exc


def save(path: Path, data: Any) -> None:
    ensure_home()
    try:
        atomic_write(path, data)
    except (OSError, TypeError, ValueError) as exc:
        raise ConfigError(f"Cannot save {path}: {exc}") from exc
