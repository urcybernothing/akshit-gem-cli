from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

from .config import HOME
from .errors import AgxError

PLUGIN_HOME = HOME / "plugins"
_SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,47}$")
MAX_SKILL_BYTES = 128 * 1024

# Built-in plugins are instruction packs (SKILL.md), never executable code.
CATALOG: dict[str, dict[str, str]] = {
    "python-pro": {
        "name": "Python Pro",
        "description": "Python debugging, testing, packaging and code review workflows.",
        "content": "# Python Pro\n\nAct as a senior Python engineer. Before changing code, inspect the project structure and existing conventions. Prefer small, typed, maintainable changes. Explain trade-offs. Add or update unittest/pytest coverage for behavior changes. Check errors, edge cases, dependency impact and Python-version compatibility. Never claim tests passed unless you ran them.",
    },
    "web-builder": {
        "name": "Web Builder",
        "description": "Plan and build responsive, accessible web applications.",
        "content": "# Web Builder\n\nAct as a senior full-stack engineer. Inspect the existing stack before choosing libraries. Build mobile-first, responsive and accessible interfaces. Keep components reusable, validate inputs on the server, handle loading/empty/error states, and avoid exposing secrets. Include a concise test and deployment checklist.",
    },
    "termux-android": {
        "name": "Termux Android",
        "description": "Android and Termux development, shell commands and ARM compatibility.",
        "content": "# Termux Android\n\nOptimize instructions for Android + Termux and ARM64. Prefer copy-pasteable commands, explain each risky command, avoid root assumptions, and do not stop existing processes unless explicitly asked. Check package availability and Python/Node compatibility. Back up files before destructive edits.",
    },
    "git-review": {
        "name": "Git Review",
        "description": "Review diffs, find regressions and prepare clean commits.",
        "content": "# Git Review\n\nReview the actual diff, not just the summary. Prioritize correctness, security, data loss, compatibility and missing tests. Cite file paths and line numbers where possible. Separate blockers from suggestions. Never rewrite history, force-push, discard user changes or commit without explicit approval.",
    },
    "security-audit": {
        "name": "Security Audit",
        "description": "Practical application security review and remediation guidance.",
        "content": "# Security Audit\n\nReview trust boundaries, authentication, authorization, input validation, secrets, dependencies, logging and file access. Demonstrate impact safely without exploiting real systems. Never print secrets. Recommend least privilege and secure defaults. Distinguish confirmed findings from hypotheses and include remediation plus regression tests.",
    },
    "api-designer": {
        "name": "API Designer",
        "description": "Design consistent REST APIs, validation and error contracts.",
        "content": "# API Designer\n\nDesign predictable APIs with consistent resource naming, validation, pagination, status codes and structured errors. Consider authentication, authorization, rate limits, idempotency, versioning and backward compatibility. Provide request/response examples and tests. Never put credentials in URLs or source control.",
    },
}


def _safe_slug(name: str) -> str:
    slug = name.strip().lower()
    if not _SLUG.fullmatch(slug):
        raise AgxError("Plugin name must use 1-49 lowercase letters, numbers or hyphens.")
    return slug


def catalog() -> list[tuple[str, str, str]]:
    return [(slug, item["name"], item["description"]) for slug, item in sorted(CATALOG.items())]


def installed() -> list[tuple[str, str]]:
    PLUGIN_HOME.mkdir(parents=True, exist_ok=True)
    result: list[tuple[str, str]] = []
    for folder in sorted(PLUGIN_HOME.iterdir()):
        manifest = folder / "plugin.json"
        skill = folder / "SKILL.md"
        if folder.is_dir() and manifest.is_file() and skill.is_file():
            try:
                data: Any = json.loads(manifest.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    raise ValueError("manifest must be an object")
                result.append((folder.name, str(data.get("name", folder.name))))
            except (OSError, json.JSONDecodeError, AttributeError, ValueError):
                result.append((folder.name, folder.name + " (invalid manifest)"))
    return result


def _write_pack(slug: str, name: str, content: str, pack_type: str) -> Path:
    target = PLUGIN_HOME / slug
    if target.exists():
        raise AgxError(f"Plugin '{slug}' is already installed. Remove it first to reinstall.")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(parents=False, exist_ok=False)
    manifest = {"name": name, "slug": slug, "version": "1.0.0", "type": pack_type}
    try:
        (target / "plugin.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        (target / "SKILL.md").write_text(content.strip() + "\n", encoding="utf-8")
    except OSError:
        import shutil
        shutil.rmtree(target, ignore_errors=True)
        raise
    return target


def install(name: str) -> Path:
    slug = _safe_slug(name)
    item = CATALOG.get(slug)
    if item is None:
        raise AgxError(f"Unknown built-in plugin '{slug}'. Run: agx plugin search")
    return _write_pack(slug, item["name"], item["content"], "instruction-pack")


def import_file(name: str, source: str) -> Path:
    """Import a Markdown instruction file as inert text; never execute it."""
    slug = _safe_slug(name)
    path = Path(source).expanduser()
    try:
        resolved = path.resolve(strict=True)
        if not resolved.is_file() or resolved.suffix.lower() not in {".md", ".markdown"}:
            raise AgxError("Plugin import accepts a local .md or .markdown file only.")
        if resolved.stat().st_size > MAX_SKILL_BYTES:
            raise AgxError(f"Skill file exceeds the {MAX_SKILL_BYTES // 1024} KiB size limit.")
        content = resolved.read_text(encoding="utf-8")
    except UnicodeDecodeError as exc:
        raise AgxError("Skill file must be valid UTF-8 Markdown.") from exc
    except OSError as exc:
        raise AgxError(f"Cannot read skill file {path}: {exc}") from exc
    if not content.strip():
        raise AgxError("Skill file is empty.")
    return _write_pack(slug, slug.replace("-", " ").title(), content, "user-instruction-pack")


def show(name: str) -> tuple[str, str]:
    slug = _safe_slug(name)
    target = PLUGIN_HOME / slug / "SKILL.md"
    if target.is_file():
        try:
            return slug, target.read_text(encoding="utf-8")
        except OSError as exc:
            raise AgxError(f"Cannot read installed skill pack '{slug}': {exc}") from exc
    item = CATALOG.get(slug)
    if item is None:
        raise AgxError(f"Plugin '{slug}' not found. Run: agx plugin search")
    return slug, item["content"]


def remove(name: str) -> None:
    import shutil
    slug = _safe_slug(name)
    target = (PLUGIN_HOME / slug).resolve()
    root = PLUGIN_HOME.resolve()
    if target.parent != root or not target.is_dir():
        raise AgxError(f"Plugin '{slug}' is not installed.")
    shutil.rmtree(target)
