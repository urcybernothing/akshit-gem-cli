from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

from . import __version__
from .agents import discover, interactive, run_prompt
from .config import CONFIG, DEFAULT, HOME, NOTES, ensure_home, load, save
from .errors import AgxError
from . import plugins
from .projects import add as add_project, all_projects, remove as remove_project, use as use_project
from .ui import BRAND, banner, color, fail, info, ok, warn


def _workspace(project: str | None) -> Path:
    return use_project(project) if project else Path.cwd().resolve()


def do_setup(_args: argparse.Namespace) -> int:
    ensure_home()
    banner()
    ok(f"Config: {CONFIG}")
    ok(f"Local data: {HOME}")
    info("Provider API keys are not stored by ROOTXAKSHIT. Configure them with your agent/provider.")
    info("Try 'agx plugin search' to browse built-in skills packs.")
    return 0


def do_doctor(_args: argparse.Namespace) -> int:
    ensure_home()
    banner()
    print(f"  {BRAND} CLI v{__version__}")
    print(f"  Platform : {platform.platform()}")
    print(f"  Python   : {sys.version.split()[0]}")
    print(f"  Data dir : {HOME}")
    print("\n  SYSTEM TOOLS")
    for executable in ("git", "python", "node", "npm", "go"):
        found = shutil.which(executable)
        print(f"  {'✔' if found else '·'} {executable:<10} {found or 'optional / not found'}")
    print("\n  AI AGENT COMMANDS")
    discover()
    print("\n  TIP: Missing agents are optional. Install one separately, then run 'agx doctor' again.")
    print("  TIP: If an agent is installed under a custom path, add that directory to PATH.")
    return 0


def do_agents(_args: argparse.Namespace) -> int:
    banner()
    discover()
    return 0


def do_project(args: argparse.Namespace) -> int:
    if args.action == "add":
        path = add_project(args.name, args.path)
        ok(f"Saved {args.name} → {path}")
    elif args.action == "list":
        projects = all_projects()
        if not projects:
            info("No saved projects. Use: agx project add NAME PATH")
        for name, path in sorted(projects.items()):
            print(f"  {name:<20} {path}")
    elif args.action == "use":
        print(use_project(args.name))
    elif args.action == "remove":
        remove_project(args.name)
        ok(f"Removed shortcut: {args.name}")
    return 0


def do_plugin(args: argparse.Namespace) -> int:
    if args.action == "search":
        banner()
        print(color("95;1", "  BUILT-IN SKILLS CATALOG"))
        for slug, name, description in plugins.catalog():
            print(f"  {slug:<18} {name} — {description}")
        print("\n  Install with: agx plugin install NAME")
    elif args.action == "list":
        items = plugins.installed()
        if not items:
            info("No skill packs installed. Browse with: agx plugin search")
        for slug, name in items:
            print(f"  ✔ {slug:<18} {name}")
    elif args.action == "install":
        path = plugins.install(args.name)
        ok(f"Installed {args.name} → {path}")
        info(f"Read the instructions with: agx plugin show {args.name}")
    elif args.action == "show":
        slug, content = plugins.show(args.name)
        print(f"\n  SKILL PACK: {slug}\n")
        print(content)
    elif args.action == "remove":
        plugins.remove(args.name)
        ok(f"Removed skill pack: {args.name}")
    return 0


def do_run(args: argparse.Namespace) -> int:
    workspace = _workspace(args.project)
    cfg = load(CONFIG, DEFAULT)
    if cfg.get("confirm_agent_runs", True):
        print(f"\n  Agent     : {args.agent}\n  Workspace : {workspace}\n  Prompt    : {args.prompt}\n")
        try:
            answer = input("  Start agent? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            warn("Cancelled.")
            return 130
        if answer not in ("y", "yes"):
            warn("Cancelled.")
            return 1
    return run_prompt(args.agent, args.prompt, str(workspace))


def do_shell(args: argparse.Namespace) -> int:
    return interactive(args.agent, str(_workspace(args.project)))


def do_config(args: argparse.Namespace) -> int:
    ensure_home()
    if args.action == "path":
        print(CONFIG)
    elif args.action == "show":
        print(json.dumps(load(CONFIG, DEFAULT), indent=2, ensure_ascii=False))
    elif args.action == "edit":
        editor = os.environ.get("EDITOR") or ("nano" if shutil.which("nano") else "vi")
        if not shutil.which(editor):
            raise AgxError(f"Editor '{editor}' not found. Set EDITOR or install nano.")
        return subprocess.run([editor, str(CONFIG)], check=False).returncode
    return 0


def do_git(args: argparse.Namespace) -> int:
    workspace = _workspace(args.project)
    if not shutil.which("git"):
        raise AgxError("Git is not installed. On Termux run: pkg install git")
    if not args.git_args:
        args.git_args = ["status"]
    try:
        return subprocess.run(["git", *args.git_args], cwd=workspace, check=False).returncode
    except OSError as exc:
        raise AgxError(f"Git failed to start: {exc}") from exc


def do_notes(args: argparse.Namespace) -> int:
    notes = load(NOTES, [])
    if not isinstance(notes, list):
        raise AgxError(f"Notes file must contain a JSON array: {NOTES}")
    if args.action == "add":
        notes.append({"text": args.text, "created": datetime.now().astimezone().isoformat(timespec="seconds")})
        save(NOTES, notes)
        ok("Note saved locally.")
    elif args.action == "list":
        if not notes:
            info("No notes yet.")
        for index, note in enumerate(notes, 1):
            if isinstance(note, dict):
                print(f"  {index:>3}. {note.get('text', '')}  ({note.get('created', 'unknown date')})")
    elif args.action == "clear":
        try:
            answer = input("Delete all local notes? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            warn("Cancelled.")
            return 130
        if answer in ("y", "yes"):
            save(NOTES, [])
            ok("Notes cleared.")
        else:
            warn("Cancelled.")
    return 0


def do_menu(_args: argparse.Namespace) -> int:
    banner()
    print(color("95;1", "  COMMAND CENTER"))
    print(color("90", "  ─────────────────────────────────────────────"))
    entries = [
        ("agx doctor", "System + agent diagnostics"),
        ("agx agents", "Detect configured AI agents"),
        ("agx plugin search", "Browse and install skills packs"),
        ("agx project list", "List saved workspaces"),
        ("agx config show", "View local settings"),
        ("agx notes list", "View local notes"),
        ("agx --help", "Show all commands"),
    ]
    for command, description in entries:
        print(f"  {color('96;1', command):<30} {description}")
    print(color("90", "  ─────────────────────────────────────────────"))
    print("  Quick start: agx project add myapp ~/projects/myapp")
    print("  Plugin guide: https://github.com/urcybernothing/akshit-gem-cli/blob/main/docs/PLUGINS.md")
    if sys.stdin.isatty():
        choices = {
            "1": ["doctor"],
            "2": ["agents"],
            "3": ["plugin", "search"],
            "4": ["project", "list"],
            "5": ["notes", "list"],
            "6": ["config", "show"],
            "7": ["--help"],
        }
        print("\\n  QUICK MENU  (0 to exit)")
        for key, label in (("1", "System diagnostics"), ("2", "AI agents"), ("3", "Browse skills/plugins"),
                           ("4", "Projects"), ("5", "Local notes"), ("6", "Configuration"), ("7", "Help")):
            print(f"  [{key}] {label}")
        try:
            choice = input("\\n  Select: ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 130
        if choice == "0":
            return 0
        if choice not in choices:
            warn("Invalid menu choice.")
            return 2
        previous = sys.argv
        try:
            sys.argv = ["agx", *choices[choice]]
            return main()
        finally:
            sys.argv = previous
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agx", description="ROOTXAKSHIT — Android-first AI developer CLI")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("setup").set_defaults(func=do_setup)
    sub.add_parser("doctor").set_defaults(func=do_doctor)
    sub.add_parser("agents").set_defaults(func=do_agents)
    sub.add_parser("menu").set_defaults(func=do_menu)

    project = sub.add_parser("project")
    actions = project.add_subparsers(dest="action", required=True)
    item = actions.add_parser("add")
    item.add_argument("name")
    item.add_argument("path")
    item.set_defaults(func=do_project)
    item = actions.add_parser("list")
    item.set_defaults(func=do_project)
    item = actions.add_parser("use")
    item.add_argument("name")
    item.set_defaults(func=do_project)
    item = actions.add_parser("remove")
    item.add_argument("name")
    item.set_defaults(func=do_project)

    plugin = sub.add_parser("plugin", help="Manage local instruction/skills packs")
    plugin_actions = plugin.add_subparsers(dest="action", required=True)
    plugin_actions.add_parser("search", help="Browse built-in skill packs").set_defaults(func=do_plugin)
    plugin_actions.add_parser("list", help="List installed skill packs").set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("install", help="Install a built-in skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("show", help="Display a skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("remove", help="Remove an installed skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)

    run = sub.add_parser("run")
    run.add_argument("--agent")
    run.add_argument("--project")
    run.add_argument("prompt")
    run.set_defaults(func=do_run)

    shell = sub.add_parser("shell")
    shell.add_argument("--agent", default="opencode")
    shell.add_argument("--project")
    shell.set_defaults(func=do_shell)

    config = sub.add_parser("config")
    config.add_argument("action", choices=("show", "edit", "path"))
    config.set_defaults(func=do_config)

    git = sub.add_parser("git")
    git.add_argument("--project")
    git.add_argument("git_args", nargs=argparse.REMAINDER)
    git.set_defaults(func=do_git)

    notes = sub.add_parser("notes")
    notes.add_argument("action", choices=("add", "list", "clear"))
    notes.add_argument("text", nargs="?")
    notes.set_defaults(func=do_notes)
    return parser


def main() -> int:
    parser = build_parser()
    if len(sys.argv) == 1:
        return do_menu(argparse.Namespace())
    args = parser.parse_args()
    if args.command == "notes" and args.action == "add" and not (args.text or "").strip():
        parser.error("notes add requires non-empty TEXT")
    try:
        if args.command == "run" and not args.agent:
            args.agent = load(CONFIG, DEFAULT).get("default_agent", "opencode")
        return args.func(args)
    except AgxError as exc:
        fail(str(exc))
        return 2
    except KeyboardInterrupt:
        warn("Interrupted.")
        return 130
    except BrokenPipeError:
        return 0
    except Exception as exc:
        fail(f"Unexpected error: {type(exc).__name__}: {exc}")
        info("Please report a bug with the command, traceback context, and version. Never include secrets.")
        if os.environ.get("AGX_DEBUG") == "1":
            raise
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
