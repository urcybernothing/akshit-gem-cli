# MCP servers on Android / Termux

ROOTXAKSHIT keeps a local registry of Model Context Protocol (MCP) stdio server definitions and exports them into supported provider project configs. The provider CLI remains responsible for starting servers, negotiating MCP, listing tools, and asking for tool permissions.

## Register a server

~~~bash
# Example: GitHub MCP server (requires Node.js / npx)
export GITHUB_PERSONAL_ACCESS_TOKEN="your-token"
agx mcp add github --env GITHUB_PERSONAL_ACCESS_TOKEN npx -y @modelcontextprotocol/server-github
agx mcp list
agx mcp show github
agx mcp doctor
~~~

The --env option accepts environment variable names, not secret values. ROOTXAKSHIT stores the names and exports a provider-supported reference such as $GITHUB_PERSONAL_ACCESS_TOKEN. The secret stays in your shell environment and is not copied into the registry or generated config.

## Export to a project

~~~bash
# Claude Code reads .mcp.json from the project root
agx mcp export --format claude --project ~/projects/demo

# Gemini CLI reads .gemini/settings.json
agx mcp export --format gemini --project ~/projects/demo
~~~

Existing JSON keys and existing MCP servers are preserved; registered server names replace same-name entries. Export creates the config with owner-only file permissions where supported. Review generated configuration before starting an agent.

## Manage servers

~~~bash
agx mcp list
agx mcp show github
agx mcp doctor
agx mcp remove github
~~~

## Security notes

- MCP servers are executable third-party programs. Review package names, source code, permissions and update behavior before registering or running them.
- A registered server is not automatically executed by ROOTXAKSHIT. Exporting writes configuration only; the selected provider CLI starts it.
- Never place token values directly in command arguments or public config files. Use environment variables and least-privilege tokens.
- Gemini exports set trust=false. Keep tool confirmations enabled and do not blindly trust unknown servers.
- This milestone supports local stdio servers and exports to Claude Code and Gemini CLI. Remote HTTP/SSE transports, Codex/OpenCode exporters, an in-process MCP client, and per-tool permission UI are not implemented yet.
- The registry is stored in ~/.akshit-gem/mcp-servers.json with owner-only permissions where supported.

## Provider references

- [Gemini CLI MCP configuration](https://github.com/google-gemini/gemini-cli/blob/main/docs/tools/mcp-server.md)
- [Claude Code MCP documentation](https://code.claude.com/docs/en/mcp)
