# Changelog

## 0.3.0-alpha.4

- Added GitHub account login using GitHub App OAuth 2.0 Device Authorization Flow for Termux and headless environments.
- Added hidden-prompt Personal Access Token fallback, account status and logout commands.
- Store credentials locally with owner-only permissions; refresh expiring GitHub App user tokens and rotate refresh tokens.
- Never print credentials or accept PATs as command-line arguments.
- Added mocked tests for device authorization, polling, PAT validation, refresh, permissions and logout.
- Requires a maintainer-registered GitHub App with Device Flow enabled and a public Client ID; no Client Secret is embedded.

## 0.3.0-alpha.3

- Added a local MCP stdio server registry with add/list/show/remove/doctor commands.
- Added Claude Code and Gemini CLI project-config export with merge-preserving behavior.
- Store only environment variable names and export references; no secret values are saved.
- Gemini MCP entries default to untrusted (trust=false).
- Added tests for registry validation, permissions, config merging and failure safety.

## 0.3.0-alpha.2

- Added bounded project instruction discovery from AGX.md, AGENTS.md, CLAUDE.md and GEMINI.md.
- Added explicit skill injection with `agx run --skill NAME`.
- Added local run history with `agx sessions list/show`; this is prompt recall, not provider-native session resume.
- Session history is stored locally with restrictive file permissions; prompts are included, so do not submit secrets.
- Added tests for instruction discovery, symlink handling, skill injection and session storage.

## 0.3.0-alpha.1

- Added `agx agent configure` to register custom agent executable templates without shell evaluation.
- Added `agx agent default` and made `agx shell` use the configured default agent.
- Added read-only, bounded `agx project scan` inventory that skips dependency/build folders and does not read source contents.
- Added `agx plugin import NAME FILE.md` for local UTF-8 Markdown skill packs (128 KiB cap, no code execution).
- Expanded tests for agent configuration, project scanning and safe Markdown imports.
- Preserved the existing local configuration and kept API credentials out of the project.

## 0.3.0-alpha

- Added a local skills-pack catalog and plugin commands: search, install, list, show and remove.
- Added six built-in instruction packs for Python, web development, Termux, Git review, security and API design.
- Plugin packs are text-only; no plugin code or install hooks are executed.
- Updated setup guidance, command center and public documentation.

## 0.2.0

- ROOTXAKSHIT branding and improved diagnostics.
- Clearer validation for agent command templates.
- Added agent discovery tests and safer test isolation.

## 0.1.0

- Initial Termux-first CLI foundation, project registry, Git passthrough and local notes.
