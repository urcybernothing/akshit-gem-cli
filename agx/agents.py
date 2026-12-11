from __future__ import annotations

import shutil
import subprocess
from typing import Any

from .config import CONFIG, DEFAULT, load
from .errors import AgentError
from .ui import info, ok

ALIASES = {"agy": "antigravity", "antigravity": "antigravity", "dsh": "deepseek", "deepseek": "deepseek"}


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


def discover() -> list[tuple[str, str | None]]:
    results = []
    for name, template in _templates("agents").items():
        if not isinstance(template, list) or not template or not all(isinstance(x, str) for x in template):
            results.append((name, None))
            continue
        results.append((name, shutil.which(template[0])))
    for name, path in results:
        print(f"  {'✔' if path else '·'} {name:<14} {path or 'not installed / invalid template'}")
    return results


def _command(name: str, section: str, prompt: str | None = None) -> list[str]:
    key = ALIASES.get(name.lower(), name.lower())
    template = _templates(section).get(key)
    if not isinstance(template, list) or not template or not all(isinstance(x, str) for x in template):
        raise AgentError(f"No valid '{key}' command template in {CONFIG} ({section}).")
    if any("\x00" in item for item in template):
        raise AgentError("Agent command contains a null byte.")
    executable = template[0]
    resolved = shutil.which(executable)
    if not resolved:
        raise AgentError(f"'{executable}' is not installed or is not on PATH. Install it from its official source.")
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
