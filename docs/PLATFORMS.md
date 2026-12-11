# Platform setup and AI agent integration

ROOTXAKSHIT is a Python CLI designed to share one command and configuration model across Android/Termux, Linux, macOS and Windows. The current alpha is a terminal application; it is not yet a native desktop GUI.

## Requirements

- Python 3.10+
- A terminal: Termux, Bash/Zsh, PowerShell or Windows Terminal
- Git recommended for project workflows
- Optional AI agent CLI installed separately

## Install ROOTXAKSHIT

### Android / Termux

```bash
pkg update -y
pkg install -y python git
git clone https://github.com/urcybernothing/akshit-gem-cli.git
cd akshit-gem-cli
python -m pip install --upgrade .
agx setup
agx doctor
```

### Linux / macOS

```bash
python3 -m pip install --user git+https://github.com/urcybernothing/akshit-gem-cli.git
agx setup
agx doctor
```

### Windows PowerShell

```powershell
py -m pip install --user git+https://github.com/urcybernothing/akshit-gem-cli.git
agx setup
agx doctor
```

If `agx` is not found after installation, check that Python's user Scripts directory is on PATH, or use an activated virtual environment.

## Claude Code

Claude Code is a separate Anthropic product. Install it from the official [Claude Code overview](https://code.claude.com/docs/en/overview), sign in using Anthropic's supported flow, and verify `claude --version`.

Official documented native install commands include:

**macOS / Linux / WSL**

```bash
curl -fsSL https://claude.ai/install.sh | bash
```

**Windows PowerShell**

```powershell
irm https://claude.ai/install.ps1 | iex
```

Then from a terminal:

```bash
agx agent default claude
agx doctor
agx shell
```

For a one-shot task:

```bash
agx run "Inspect this project, explain its architecture, and suggest tests"
```

The default Claude adapter uses `claude -p PROMPT` for one-shot prompts and `claude` for interactive sessions. You can change the command template with `agx agent configure` if the provider changes its CLI syntax.

ROOTXAKSHIT does not install Claude Code, manage Anthropic subscriptions, store Anthropic credentials or bypass Claude's own permission prompts. Provider authentication and usage are governed by Anthropic.

### Android / Termux note

Anthropic's native install documentation lists desktop operating systems and does not promise native Termux/Android ARM64 support. Do not assume the desktop installer works in Termux. Use Claude Code on a supported desktop, or use a supported browser/app workflow where available. ROOTXAKSHIT can manage a CLI agent only when its executable actually runs on the device.

## Other agents

Install each agent from its official source. Configure a custom executable and arguments:

```bash
agx agent configure my-agent my-agent-cli --model fast
agx agent default my-agent
agx doctor
```

The command is stored as an argument array and launched without a shell. Confirm provider-specific syntax in its own documentation.

## Desktop GUI direction

A native desktop app is planned as a separate UI that will call the same shared ROOTXAKSHIT core. It is not included in the current alpha CLI. The intended desktop experience includes project selection, agent/session management, terminal access, diff review and permission prompts. The CLI remains the lightweight mobile interface.
