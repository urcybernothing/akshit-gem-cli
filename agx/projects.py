from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from .config import PROJECTS, load, save
from .errors import ProjectError


def all_projects() -> dict[str, str]:
    data = load(PROJECTS, {})
    if not isinstance(data, dict):
        raise ProjectError(f"Project registry {PROJECTS} must contain a JSON object.")
    return data


def add(name: str, path: str) -> Path:
    if not name.strip() or any(ch.isspace() for ch in name):
        raise ProjectError("Project name must be non-empty and contain no spaces.")
    candidate = Path(path).expanduser()
    try:
        resolved = candidate.resolve(strict=True)
    except OSError as exc:
        raise ProjectError(f"Cannot resolve project path {candidate}: {exc}") from exc
    if not resolved.is_dir():
        raise ProjectError(f"Project path is not a directory: {resolved}")
    data = all_projects()
    data[name] = str(resolved)
    save(PROJECTS, data)
    return resolved


def use(name: str) -> Path:
    data = all_projects()
    if name not in data:
        raise ProjectError(f"Unknown project '{name}'. Run: agx project list")
    path = Path(data[name]).expanduser()
    if not path.is_dir():
        raise ProjectError(f"Saved project path no longer exists: {path}")
    return path.resolve()


def scan(name: str, max_files: int = 120) -> dict[str, Any]:
    """Return a bounded, read-only project inventory; never reads file contents."""
    root = use(name)
    ignored = {".git", "node_modules", ".venv", "venv", "__pycache__", ".next", "dist", "build"}
    files: list[str] = []
    directories = 0
    total_files = 0
    for current, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = sorted(d for d in dirnames if d not in ignored and not (Path(current) / d).is_symlink())
        directories += len(dirnames)
        for filename in sorted(filenames):
            full = Path(current) / filename
            if full.is_symlink():
                continue
            total_files += 1
            if len(files) < max_files:
                files.append(full.relative_to(root).as_posix())
    return {"path": root, "directories": directories, "files": total_files,
            "shown": files, "truncated": total_files > len(files)}


def remove(name: str) -> None:
    data = all_projects()
    if name not in data:
        raise ProjectError(f"Unknown project '{name}'.")
    del data[name]
    save(PROJECTS, data)
