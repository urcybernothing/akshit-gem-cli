from __future__ import annotations

import re
import shutil
import subprocess
from typing import Any

from .config import CONFIG, DEFAULT, load, save
from .errors import AgentError
from .ui import info, ok, warn

ALIASES = {"agy": "antigravity", "antigravity": "antigravity", "dsh": "deepseek", "deepseek": "deepseek"}
_NAME = re.compile(r"^[a-z][a-z0-9_-]{0,31}$")


def config() -> dict[str, Any]:
    data = load(CONFIG, DEFAULT)
    if not isinstance(data, dict):
        raise AgentError(f"Configuration must be a JSON object: {CONFIG}")
    return data


def _templates(section: str) -> dict[str, list[str]]:
    values = config().get(section, {})
    if not isinstance(values, dict):
        raise AgentError(f"'{section}' in {CONFIG} must be a JSON object.")
    return values


def _valid_template(template: Any) -> bool:
    return (
        isinstance(template, list)
        and bool(template)
        and all(isinstance(item, str) and item.strip() and "\x00" not in item for item in template)
    )


def discover() -> list[tuple[str, str | None]]:
    """Report configured agents, distinguishing bad config from missing programs."""
    results: list[tuple[str, str | None]] = []
    templates = _templates("agents")
    if not templates:
        info(f"No agents configured. Edit {CONFIG} to add command templates.")
        return results
    for name, template in templates.items():
        if not _valid_template(template):
            warn(f"{name:<14} INVALID CONFIG  → check agents.{name} in {CONFIG}")
            results.append((name, None))
            continue
        executable = template[0]
        resolved = shutil.which(executable)
        if resolved:
            ok(f"{name:<14} READY           → {resolved}")
        else:
            warn(f"{name:<14} NOT INSTALLED   → command '{executable}' not found on PATH")
        results.append((name, resolved))
    return results


def configure(name: str, executable: str, arguments: list[str] | None = None) -> None:
    key = name.strip().lower()
    if not _NAME.fullmatch(key):
        raise AgentError("Agent name must start with a letter and contain only letters, numbers, _ or - (max 32).")
    if not executable.strip() or any(ch.isspace() for ch in executable) or "\x00" in executable:
        raise AgentError("Executable must be one command name or an absolute path (no spaces).")
    args = list(arguments or [])
    if any(not isinstance(arg, str) or not arg.strip() or "\x00" in arg for arg in args):
        raise AgentError("Agent arguments must be non-empty text values.")
    if "{prompt}" not in args:
        args.append("{prompt}")
    interactive_args = [executable]
    data = config()
    commands = data.setdefault("agents", {})
    interactive_commands = data.setdefault("interactive_agents", {})
    if not isinstance(commands, dict) or not isinstance(interactive_commands, dict):
        raise AgentError("Agent configuration sections must be JSON objects.")
    commands[key] = [executable, *args]
    interactive_commands[key] = interactive_args
    save(CONFIG, data)


def set_default(name: str) -> None:
    key = ALIASES.get(name.lower(), name.lower())
    data = config()
    commands = data.get("agents", {})
    if not isinstance(commands, dict) or key not in commands or not _valid_template(commands[key]):
        raise AgentError(f"Agent '{key}' has no valid command. Configure it first with: agx agent configure {key} COMMAND")
    data["default_agent"] = key
    save(CONFIG, data)


def _command(name: str, section: str, prompt: str | None = None) -> list[str]:
    key = ALIASES.get(name.lower(), name.lower())
    template = _templates(section).get(key)
    if not _valid_template(template):
        raise AgentError(f"No valid '{key}' command template in {CONFIG} ({section}).")
    executable = template[0]
    resolved = shutil.which(executable)
    if not resolved:
        hint = "Install the agent CLI from its official source, then reopen Termux."
        raise AgentError(f"'{executable}' is not installed or not on PATH. {hint}")
    args: list[str] = [resolved]
    has_prompt = False
    for item in template[1:]:
        if item == "{prompt}":
            has_prompt = True
            if prompt is not None:
                args.append(prompt)
        else:
            args.append(item)
    if prompt is not None and not has_prompt:
        args.append(prompt)
    return args


def run_prompt(name: str, prompt: str, cwd: str) -> int:
    if not prompt.strip():
        raise AgentError("Prompt cannot be empty.")
    cmd = _command(name, "agents", prompt)
    info(f"Launching {name} in {cwd}")
    try:
        return subprocess.run(cmd, cwd=cwd, check=False).returncode
    except KeyboardInterrupt:
        return 130
    except OSError as exc:
        raise AgentError(f"Could not start {name}: {exc}") from exc


def interactive(name: str, cwd: str) -> int:
    cmd = _command(name, "interactive_agents")
    ok(f"Starting interactive {name} session in {cwd}")
    try:
        return subprocess.run(cmd, cwd=cwd, check=False).returncode
    except KeyboardInterrupt:
        return 130
    except OSError as exc:
        raise AgentError(f"Could not start {name}: {exc}") from exc
