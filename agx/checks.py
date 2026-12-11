from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .errors import AgxError


IGNORED = {"node_modules", ".git", ".venv", "venv", "__pycache__", "dist", "build"}
MAX_WALK_DIRS = 500


def _has_python_tests(root: Path) -> bool:
    return any((root / name).exists() for name in ("tests", "test", "pytest.ini", "tox.ini"))


def _node_test(root: Path) -> list[str] | None:
    manifest = root / "package.json"
    if not manifest.is_file():
        return None
    try:
        data: Any = json.loads(manifest.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AgxError(f"Cannot read {manifest}: {exc}") from exc
    scripts = data.get("scripts", {}) if isinstance(data, dict) else {}
    if not isinstance(scripts, dict) or not isinstance(scripts.get("test"), str):
        return None
    if (root / "bun.lockb").exists() or (root / "bun.lock").exists():
        manager = "bun"
    elif (root / "pnpm-lock.yaml").exists():
        manager = "pnpm"
    elif (root / "yarn.lock").exists():
        manager = "yarn"
    else:
        manager = "npm"
    executable = shutil.which(manager)
    if not executable:
        return [manager, "test"]
    return [executable, "test"]


def discover_checks(root: Path) -> list[dict[str, Any]]:
    """Discover conventional test commands without installing or changing dependencies."""
    root = root.resolve()
    checks: list[dict[str, Any]] = []
    node = _node_test(root)
    if node:
        checks.append({"name": "Node.js tests", "command": node, "available": shutil.which(node[0]) is not None})
    elif _has_python_tests(root):
        if shutil.which("pytest") or _module_available("pytest"):
            checks.append({"name": "Python tests (pytest)", "command": [shutil.which("pytest") or shutil.which("python") or "python", "-m", "pytest"], "available": True})
        else:
            checks.append({"name": "Python tests (unittest)", "command": [shutil.which("python") or "python", "-m", "unittest", "discover", "-s", "tests", "-v"], "available": True})
    if (root / "go.mod").is_file():
        checks.append({"name": "Go tests", "command": ["go", "test", "./..."], "available": shutil.which("go") is not None})
    if (root / "Cargo.toml").is_file():
        checks.append({"name": "Rust tests", "command": ["cargo", "test"], "available": shutil.which("cargo") is not None})
    return checks


def _module_available(name: str) -> bool:
    import importlib.util
    return importlib.util.find_spec(name) is not None


def run_checks(root: Path, dry_run: bool = False) -> dict[str, Any]:
    root = root.resolve(strict=True)
    if not root.is_dir():
        raise AgxError(f"Project path is not a directory: {root}")
    checks = discover_checks(root)
    results: list[dict[str, Any]] = []
    for check in checks:
        command = check["command"]
        if not check["available"]:
            results.append({**check, "status": "missing"})
            continue
        if dry_run:
            results.append({**check, "status": "planned"})
            continue
        try:
            proc = subprocess.run(command, cwd=root, check=False)
            status = "passed" if proc.returncode == 0 else "failed"
            results.append({**check, "status": status, "returncode": proc.returncode})
        except OSError as exc:
            results.append({**check, "status": "error", "error": str(exc)})
    return {"root": root, "results": results, "dry_run": dry_run}
