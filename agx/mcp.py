from __future__ import annotations

import json
import os
import re
import shutil
from pathlib import Path
from typing import Any

from .config import HOME
from .errors import AgxError

REGISTRY = HOME / "mcp-servers.json"
NAME_RE = re.compile(r"^[a-z][a-z0-9_-]{0,39}$")
ENV_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _load() -> dict[str, Any]:
    if not REGISTRY.exists():
        return {}
    try:
        data = json.loads(REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AgxError(f"Cannot read MCP registry {REGISTRY}: {exc}") from exc
    if not isinstance(data, dict):
        raise AgxError(f"MCP registry must be a JSON object: {REGISTRY}")
    return data


def _save(data: dict[str, Any]) -> None:
    REGISTRY.parent.mkdir(parents=True, exist_ok=True)
    temporary = REGISTRY.with_suffix(".tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.chmod(temporary, 0o600)
        temporary.replace(REGISTRY)
        os.chmod(REGISTRY, 0o600)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise AgxError(f"Cannot save MCP registry {REGISTRY}: {exc}") from exc


def _validate(name: str, command: str, args: list[str], env_vars: list[str]) -> None:
    if not NAME_RE.fullmatch(name):
        raise AgxError("MCP name must start with a lowercase letter and contain only a-z, 0-9, '_' or '-'.")
    if not isinstance(command, str) or not command.strip() or "\x00" in command:
        raise AgxError("MCP command must be a non-empty executable name or path.")
    if not isinstance(args, list) or any(not isinstance(arg, str) or "\x00" in arg for arg in args):
        raise AgxError("MCP arguments must be strings without null bytes.")
    if any(not ENV_RE.fullmatch(key) for key in env_vars):
        raise AgxError("Environment variable names must use letters, digits and underscores, and cannot start with a digit.")
    if len(set(env_vars)) != len(env_vars):
        raise AgxError("Environment variable names must be unique.")


def add(name: str, command: str, args: list[str] | None = None,
        env_vars: list[str] | None = None) -> None:
    args = list(args or [])
    env_vars = list(env_vars or [])
    _validate(name, command, args, env_vars)
    data = _load()
    if name in data:
        raise AgxError(f"MCP server '{name}' already exists. Remove it before replacing.")
    data[name] = {"command": command, "args": args, "env_vars": env_vars}
    _save(data)


def all_servers() -> dict[str, Any]:
    data = _load()
    for name, item in data.items():
        if not isinstance(item, dict):
            raise AgxError(f"Invalid MCP server entry '{name}' in {REGISTRY}.")
        _validate(name, item.get("command"), item.get("args", []), item.get("env_vars", []))
    return data


def show(name: str) -> dict[str, Any]:
    data = all_servers()
    if name not in data:
        raise AgxError(f"Unknown MCP server '{name}'. Run: agx mcp list")
    return data[name]


def remove(name: str) -> None:
    data = all_servers()
    if name not in data:
        raise AgxError(f"Unknown MCP server '{name}'.")
    del data[name]
    _save(data)


def doctor() -> list[dict[str, Any]]:
    results = []
    for name, item in all_servers().items():
        command = item["command"]
        found = shutil.which(command) if not Path(command).is_absolute() else (command if Path(command).is_file() else None)
        missing_env = [key for key in item.get("env_vars", []) if not os.environ.get(key)]
        results.append({"name": name, "command_found": bool(found), "resolved_command": found,
                        "missing_env": missing_env})
    return results


def export(format_name: str, project: str | Path) -> Path:
    """Merge registered stdio servers into a provider-native project config."""
    if format_name not in ("claude", "gemini"):
        raise AgxError("Supported MCP export formats: claude, gemini.")
    root = Path(project).expanduser()
    try:
        root = root.resolve(strict=True)
    except OSError as exc:
        raise AgxError(f"Project directory does not exist: {root}") from exc
    if not root.is_dir():
        raise AgxError(f"Project path is not a directory: {root}")

    target = root / ".mcp.json" if format_name == "claude" else root / ".gemini" / "settings.json"
    config: dict[str, Any] = {}
    if target.exists():
        try:
            loaded = json.loads(target.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise AgxError(f"Cannot merge MCP servers: existing config is unreadable ({target}): {exc}") from exc
        if not isinstance(loaded, dict):
            raise AgxError(f"Existing provider config must be a JSON object: {target}")
        config = loaded

    servers = config.get("mcpServers", {})
    if not isinstance(servers, dict):
        raise AgxError(f"Existing mcpServers must be a JSON object: {target}")
    for name, item in all_servers().items():
        entry: dict[str, Any] = {"command": item["command"], "args": item["args"]}
        if item.get("env_vars"):
            entry["env"] = {key: "$" + key for key in item["env_vars"]}
        if format_name == "gemini":
            entry["trust"] = False
        servers[name] = entry
    config["mcpServers"] = servers

    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    try:
        temporary.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        os.chmod(temporary, 0o600)
        temporary.replace(target)
        os.chmod(target, 0o600)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise AgxError(f"Cannot write provider MCP config {target}: {exc}") from exc
    return target
