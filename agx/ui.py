from __future__ import annotations

import os
import sys


def color(code: str, value: str) -> str:
    if not sys.stdout.isatty() or os.environ.get("NO_COLOR") or os.environ.get("TERM") == "dumb":
        return value
    return f"\033[{code}m{value}\033[0m"


def banner() -> None:
    print(color("96;1", r"""
   ▄▀█ █▄ █ █ █ ▀█▀
   █▀█ █ ▀█ █ █  █
       A K S H I T   G E M
"""))
    print(color("90", "   ANDROID • TERMUX • MULTI-AGENT WORKSTATION\n"))


def ok(message: str) -> None:
    print(color("92;1", "  ✔ ") + message)


def warn(message: str) -> None:
    print(color("93;1", "  ! ") + message)


def fail(message: str) -> None:
    print(color("91;1", "  ✖ ") + message)


def info(message: str) -> None:
    print(color("96", "  › ") + message)
