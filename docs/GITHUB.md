# GitHub account connection

ROOTXAKSHIT supports GitHub's official OAuth 2.0 Device Authorization Flow, designed for command-line and headless applications. A manually entered Personal Access Token (PAT) is also available as a fallback.

## One-time app setup (maintainer)

A maintainer must create a **GitHub App** for ROOTXAKSHIT and:

1. Enable **Device Flow** in the GitHub App settings.
2. Configure only the GitHub App permissions the product actually needs. Start with no repository permissions for account-identity-only use; add least-privilege permissions when repository features are implemented.
3. Publish the GitHub App Client ID. A Client ID is public; never embed or distribute a Client Secret in the CLI.
4. Never ask users to paste a GitHub password or share their device code.

GitHub App device flow uses the Client ID and the `offline_access` scope. GitHub returns a short-lived user access token and a refresh token. ROOTXAKSHIT refreshes an expiring access token when needed.

## Configure the Client ID

Set the public Client ID in Termux. Replace the placeholder with the Client ID from the ROOTXAKSHIT GitHub App:

~~~bash
echo 'export AGX_GITHUB_CLIENT_ID="YOUR_GITHUB_APP_CLIENT_ID"' >> ~/.bashrc
source ~/.bashrc
~~~

For zsh, put the export in `~/.zshrc` instead.

## Browser/device login

~~~bash
agx github login
~~~

ROOTXAKSHIT requests a one-time code, displays the verification URL and code, and attempts to open the URL with `termux-open-url`. If it cannot open the browser automatically, open the displayed URL yourself and enter the code. Keep the code private and approve only the ROOTXAKSHIT app you intended to connect.

Check the connection:

~~~bash
agx github status
~~~

The CLI polls according to GitHub's returned interval and stops when authorization succeeds, is denied, or expires.

## Personal Access Token fallback

~~~bash
agx github login --pat
~~~

The token is requested with a hidden prompt, validated against GitHub, and stored locally. Do not pass a token as a command-line argument: command arguments may be saved in shell history or visible to other local processes. Use a fine-grained PAT with the minimum permissions needed.

## Disconnect

~~~bash
agx github logout
~~~

Credentials are stored in `~/.akshit-gem/github-auth.json` with owner-only file permissions where supported. They are not printed by `status`, included in diagnostics, or committed to the repository.

## Current scope and limitations

- This milestone implements login, identity verification, local credential storage, refresh-token rotation, status and logout.
- It does not yet list repositories, create issues or pull requests, or automatically configure third-party provider CLIs / MCP servers.
- GitHub App registration and Device Flow enablement are maintainer prerequisites. Until ROOTXAKSHIT publishes its official Client ID, users must supply their own app's Client ID via `AGX_GITHUB_CLIENT_ID`.
- PAT support is a fallback; ROOTXAKSHIT never receives a password.
