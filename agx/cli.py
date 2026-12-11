from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import getpass
import webbrowser

from . import __version__
from .agents import configure as configure_agent, discover, interactive, run_prompt, set_default
from .config import CONFIG, DEFAULT, HOME, NOTES, ensure_home, load, save
from .errors import AgxError
from . import plugins, mcp, github_auth, checks
from .context import build as build_context
from .sessions import get as get_session, list_sessions, record as record_session
from .projects import add as add_project, all_projects, remove as remove_project, scan as scan_project, use as use_project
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
    print("\n  TIP: Missing agents are optional. Configure one with 'agx agent configure'.")
    print("  TIP: Set your preferred default with 'agx agent default NAME'.")
    return 0


def do_agents(_args: argparse.Namespace) -> int:
    banner()
    discover()
    return 0


def do_agent(args: argparse.Namespace) -> int:
    if args.action == "list":
        banner()
        discover()
    elif args.action == "configure":
        configure_agent(args.name, args.executable, args.arguments)
        ok(f"Saved command template for {args.name}.")
        info(f"Check availability with: agx doctor")
    elif args.action == "default":
        set_default(args.name)
        ok(f"Default agent set to {args.name}.")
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
    elif args.action == "scan":
        result = scan_project(args.name)
        print(f"\n  PROJECT: {args.name}")
        print(f"  Path       : {result['path']}")
        print(f"  Directories: {result['directories']}")
        print(f"  Files      : {result['files']}")
        print("\n  FILE OVERVIEW")
        for filename in result["shown"]:
            print(f"  · {filename}")
        if result["truncated"]:
            info("File list capped at 120 entries; ignored folders include .git, node_modules and virtual environments.")
        if (Path(result["path"]) / ".git").exists() and shutil.which("git"):
            proc = subprocess.run(["git", "status", "--short", "--branch"], cwd=result["path"],
                                  capture_output=True, text=True, check=False)
            print("\n  GIT STATUS")
            print(proc.stdout.rstrip() or "  (clean)")
    return 0


def do_plugin(args: argparse.Namespace) -> int:
    if args.action == "search":
        banner()
        print(color("95;1", "  BUILT-IN SKILLS CATALOG"))
        for slug, name, description in plugins.catalog():
            print(f"  {slug:<18} {name} — {description}")
        print("\n  Install with: agx plugin install NAME")
        print("  Import your own Markdown: agx plugin import NAME FILE.md")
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
    elif args.action == "import":
        path = plugins.import_file(args.name, args.file)
        ok(f"Imported Markdown instructions → {path}")
        info("This pack is inert text; ROOTXAKSHIT will not execute it.")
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
    skill_names = args.skill or []
    context_text, context_sources = build_context(workspace, skill_names)
    effective_prompt = context_text + args.prompt if context_text else args.prompt
    cfg = load(CONFIG, DEFAULT)
    if cfg.get("confirm_agent_runs", True):
        print(f"\n  Agent     : {args.agent}\n  Workspace : {workspace}")
        print(f"  Context   : {', '.join(context_sources) if context_sources else 'none'}")
        print(f"  Prompt    : {args.prompt}\n")
        try:
            answer = input("  Start agent? [y/N] ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            warn("Cancelled.")
            return 130
        if answer not in ("y", "yes"):
            warn("Cancelled.")
            return 1
    result = run_prompt(args.agent, effective_prompt, str(workspace))
    session_id = record_session(args.agent, str(workspace), args.prompt, context_sources, result)
    info(f"Local session saved: {session_id} (history stores the prompt; avoid including secrets).")
    return result


def do_check(args: argparse.Namespace) -> int:
    workspace = _workspace(args.project)
    result = checks.run_checks(workspace, dry_run=args.dry_run)
    print(f"\n  PROJECT CHECK: {workspace}")
    if not result["results"]:
        info("No supported test configuration found. Add tests or a conventional test script, then run agx check.")
        return 0
    failed = False
    for item in result["results"]:
        command = " ".join(item["command"])
        status = item["status"]
        if status == "passed":
            ok(f"{item['name']}: passed")
        elif status == "planned":
            info(f"{item['name']}: would run: {command}")
        elif status == "missing":
            warn(f"{item['name']}: required command not installed ({item['command'][0]})")
            failed = True
        else:
            warn(f"{item['name']}: {status} — {command}")
            if item.get("error"):
                info(item["error"])
            failed = True
    if args.dry_run:
        info("Dry run only; no test commands were executed.")
    return 1 if failed else 0


def do_mcp(args: argparse.Namespace) -> int:
    if args.action == "add":
        mcp.add(args.name, args.command, args.arguments, args.env or [])
        ok(f"Registered MCP server: {args.name}")
        info("Server commands are trusted executable code. Review the command and package before exporting.")
    elif args.action == "list":
        items = mcp.all_servers()
        if not items:
            info("No MCP servers registered. Add one with: agx mcp add NAME COMMAND [ARGS...]")
        for name, item in sorted(items.items()):
            print(f"  {name:<18} {item['command']} {' '.join(item['args'])}")
            if item.get("env_vars"):
                print(f"  {'':18} env references: {', '.join(item['env_vars'])}")
    elif args.action == "show":
        item = mcp.show(args.name)
        print(json.dumps({"name": args.name, **item}, indent=2, ensure_ascii=False))
    elif args.action == "remove":
        mcp.remove(args.name)
        ok(f"Removed MCP server: {args.name}")
    elif args.action == "doctor":
        results = mcp.doctor()
        if not results:
            info("No MCP servers registered.")
        for item in results:
            status = "✔" if item["command_found"] and not item["missing_env"] else "!"
            print(f"  {status} {item['name']:<18} {item['resolved_command'] or 'COMMAND NOT FOUND'}")
            if item["missing_env"]:
                print(f"  {'':21} missing environment variables: {', '.join(item['missing_env'])}")
    elif args.action == "export":
        project = _workspace(args.project) if args.project else Path.cwd()
        target = mcp.export(args.format, project)
        ok(f"Exported {args.format} MCP configuration → {target}")
        info("Only variable references are exported; set required environment variables in your shell.")
        info("The target config is merged, not replaced. Review it before starting your agent.")
    return 0


def do_github(args: argparse.Namespace) -> int:
    if args.action == "login":
        if args.pat:
            try:
                token = getpass.getpass("GitHub Personal Access Token (input hidden): ").strip()
            except (EOFError, KeyboardInterrupt):
                warn("Cancelled.")
                return 130
            result = github_auth.login_with_pat(token)
        else:
            client_id = github_auth.resolve_client_id(args.client_id)
            device = github_auth.request_device_code(client_id)
            print("\n  GITHUB DEVICE LOGIN")
            print(f"  Open : {device['verification_uri']}")
            print(f"  Code : {device['user_code']}")
            print("  Enter this code on GitHub. Keep it private; it expires shortly.")
            opener = shutil.which("termux-open-url")
            if opener:
                subprocess.Popen([opener, str(device["verification_uri"])],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                webbrowser.open(str(device["verification_uri"]))
            info("Waiting for GitHub authorization...")
            token_data = github_auth.poll_for_token(client_id, device)
            result = github_auth.login_with_device_token(client_id, token_data)
        ok(f"Connected GitHub account: @{result['login']}")
        info("Credentials saved locally with owner-only permissions.")
    elif args.action == "status":
        result = github_auth.status()
        print(f"  GitHub account : @{result['login']}")
        print(f"  Login method   : {result['auth_method']}")
        if result.get("expires_at"):
            expires = datetime.fromtimestamp(int(result["expires_at"]), timezone.utc).astimezone()
            print(f"  Access token   : expires {expires.isoformat(timespec='minutes')}")
        else:
            print("  Access token   : expiry not provided by GitHub")
        ok("GitHub connection verified.")
    elif args.action == "logout":
        if github_auth.logout():
            ok("GitHub credentials removed from this device.")
        else:
            info("No GitHub account was connected.")
    return 0


def do_sessions(args: argparse.Namespace) -> int:
    if args.action == "list":
        items = list_sessions(args.limit)
        if not items:
            info("No local agent sessions yet. Start one with: agx run \"your task\"")
        for item in items:
            print(f"  {item.get('id', '?')}  {item.get('created', '')}  {item.get('agent', '?'):<12} exit={item.get('exit_code', '?')}  {item.get('project', '')}")
    elif args.action == "show":
        item = get_session(args.session_id)
        print(f"\n  SESSION: {item['id']}")
        print(f"  Created : {item.get('created', '')}")
        print(f"  Agent   : {item.get('agent', '')}")
        print(f"  Project : {item.get('project', '')}")
        print(f"  Skills  : {', '.join(item.get('skills', [])) or 'none'}")
        print(f"  Exit    : {item.get('exit_code', '')}")
        print("\n  PROMPT\n")
        print(item.get("prompt", ""))
    return 0


def do_shell(args: argparse.Namespace) -> int:
    agent = args.agent or load(CONFIG, DEFAULT).get("default_agent", "opencode")
    return interactive(agent, str(_workspace(args.project)))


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
    print(color("95;1", "  ROOTXAKSHIT COMMAND CENTER"))
    entries = [
        ("agx doctor", "System + agent diagnostics"),
        ("agx check", "Run detected project tests"),
        ("agx agent list", "View configured AI agents"),
        ("agx plugin search", "Browse skills and plugins"),
        ("agx project list", "List saved workspaces"),
        ("agx notes list", "View local notes"),
        ("agx config show", "View local settings"),
        ("agx --help", "Show all commands"),
    ]
    for command, description in entries:
        print(f"  {color('96;1', command):<30} {description}")
    print("\n  QUICK MENU  (0 to exit)")
    if not sys.stdin.isatty():
        print("  Run 'agx menu' in an interactive terminal to select an action.")
        return 0
    choices = {
        "1": ["doctor"], "2": ["check"], "3": ["agent", "list"], "4": ["plugin", "search"],
        "5": ["project", "list"], "6": ["notes", "list"], "7": ["config", "show"],
        "8": ["--help"],
    }
    for key, label in (("1", "System diagnostics"), ("2", "Run project tests"), ("3", "AI agents"),
                       ("4", "Browse skills/plugins"), ("5", "Projects"), ("6", "Local notes"),
                       ("7", "Configuration"), ("8", "Help")):
        print(f"  [{key}] {label}")
    try:
        choice = input("\n  Select: ").strip()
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


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="agx", description="ROOTXAKSHIT — Android-first AI developer CLI")
    sub = parser.add_subparsers(dest="command")
    sub.add_parser("setup").set_defaults(func=do_setup)
    sub.add_parser("doctor").set_defaults(func=do_doctor)
    sub.add_parser("agents").set_defaults(func=do_agents)
    sub.add_parser("menu").set_defaults(func=do_menu)

    agent = sub.add_parser("agent", help="Configure and select AI coding agents")
    agent_actions = agent.add_subparsers(dest="action", required=True)
    agent_actions.add_parser("list", help="List configured agents").set_defaults(func=do_agent)
    item = agent_actions.add_parser("configure", help="Set an agent command template")
    item.add_argument("name")
    item.add_argument("executable")
    item.add_argument("arguments", nargs=argparse.REMAINDER)
    item.set_defaults(func=do_agent)
    item = agent_actions.add_parser("default", help="Choose the default agent")
    item.add_argument("name")
    item.set_defaults(func=do_agent)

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
    item = actions.add_parser("scan", help="Read-only project file overview")
    item.add_argument("name")
    item.set_defaults(func=do_project)

    plugin = sub.add_parser("plugin", help="Manage local instruction/skills packs")
    plugin_actions = plugin.add_subparsers(dest="action", required=True)
    plugin_actions.add_parser("search", help="Browse built-in skill packs").set_defaults(func=do_plugin)
    plugin_actions.add_parser("list", help="List installed skill packs").set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("install", help="Install a built-in skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("import", help="Import a local Markdown instruction pack")
    item.add_argument("name")
    item.add_argument("file")
    item.set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("show", help="Display a skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)
    item = plugin_actions.add_parser("remove", help="Remove an installed skill pack")
    item.add_argument("name")
    item.set_defaults(func=do_plugin)

    check = sub.add_parser("check", help="Auto-detect and run existing project tests")
    check.add_argument("--project", help="Named workspace from agx project add")
    check.add_argument("--dry-run", action="store_true", help="Show detected test commands without running them")
    check.set_defaults(func=do_check)

    run = sub.add_parser("run")
    run.add_argument("--agent")
    run.add_argument("--project")
    run.add_argument("--skill", action="append", help="Add an installed skill pack (repeatable)")
    run.add_argument("prompt")
    run.set_defaults(func=do_run)

    shell = sub.add_parser("shell")
    shell.add_argument("--agent")
    shell.add_argument("--project")
    shell.set_defaults(func=do_shell)

    config = sub.add_parser("config")
    config.add_argument("action", choices=("show", "edit", "path"))
    config.set_defaults(func=do_config)

    git = sub.add_parser("git")
    git.add_argument("--project")
    git.add_argument("git_args", nargs=argparse.REMAINDER)
    git.set_defaults(func=do_git)

    mcp_parser = sub.add_parser("mcp", help="Register and export Model Context Protocol servers")
    mcp_actions = mcp_parser.add_subparsers(dest="action", required=True)
    item = mcp_actions.add_parser("add", help="Register a local stdio MCP server")
    item.add_argument("name")
    item.add_argument("--env", action="append", help="Environment variable name to pass by reference (repeatable)")
    item.add_argument("command")
    item.add_argument("arguments", nargs=argparse.REMAINDER)
    item.set_defaults(func=do_mcp)
    item = mcp_actions.add_parser("list")
    item.set_defaults(func=do_mcp)
    item = mcp_actions.add_parser("show")
    item.add_argument("name")
    item.set_defaults(func=do_mcp)
    item = mcp_actions.add_parser("remove")
    item.add_argument("name")
    item.set_defaults(func=do_mcp)
    item = mcp_actions.add_parser("doctor", help="Check commands and required environment variables")
    item.set_defaults(func=do_mcp)
    item = mcp_actions.add_parser("export", help="Merge registered servers into provider project config")
    item.add_argument("--format", choices=("claude", "gemini"), required=True)
    item.add_argument("--project")
    item.set_defaults(func=do_mcp)

    github = sub.add_parser("github", help="Connect and manage a GitHub account")
    github_actions = github.add_subparsers(dest="action", required=True)
    item = github_actions.add_parser("login", help="Connect through browser device login or a PAT")
    item.add_argument("--client-id", help="Public GitHub App Client ID (or set AGX_GITHUB_CLIENT_ID)")
    item.add_argument("--pat", action="store_true", help="Prompt for a Personal Access Token instead")
    item.set_defaults(func=do_github)
    item = github_actions.add_parser("status", help="Verify the connected GitHub account")
    item.set_defaults(func=do_github)
    item = github_actions.add_parser("logout", help="Remove locally stored GitHub credentials")
    item.set_defaults(func=do_github)

    sessions = sub.add_parser("sessions", help="View local agent run history")
    session_actions = sessions.add_subparsers(dest="action", required=True)
    item = session_actions.add_parser("list")
    item.add_argument("--limit", type=int, default=20)
    item.set_defaults(func=do_sessions)
    item = session_actions.add_parser("show")
    item.add_argument("session_id")
    item.set_defaults(func=do_sessions)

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
