# ROOTXAKSHIT Security Policy

## Reporting a vulnerability

Do not publish exploit details in a public issue. Use GitHub's private vulnerability reporting feature if enabled for this repository. Otherwise contact the maintainers privately through the contact method listed in the GitHub profile.

Include affected version, Android / Termux details, reproduction steps, impact, and a suggested mitigation where possible. Do not include real tokens or personal data.

## Security model

ROOTXAKSHIT launches other programs under the current user's permissions. It is not a sandbox and cannot guarantee that an agent will restrict itself to the selected project. Treat agent prompts, MCP servers, plugins, and downloaded skills as untrusted input. Review commands and diffs; back up important files; avoid root; and keep secrets out of project directories and Git.
