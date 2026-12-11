from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .config import HOME
from .errors import AgxError

AUTH_FILE = HOME / "github-auth.json"
DEVICE_CODE_URL = "https://github.com/login/device/code"
TOKEN_URL = "https://github.com/login/oauth/access_token"
API_USER_URL = "https://api.github.com/user"
DEVICE_GRANT = "urn:ietf:params:oauth:grant-type:device_code"
# Public OAuth Client ID for the official ROOTXAKSHIT GitHub App.
# Client IDs are not secrets; never add a Client Secret to this CLI.
DEFAULT_CLIENT_ID = "Iv23lidzAiZvqIh9UnX6"


def resolve_client_id(override: str | None = None) -> str:
    """Resolve the OAuth client ID: explicit override, environment, then app default."""
    return (override or os.environ.get("AGX_GITHUB_CLIENT_ID") or DEFAULT_CLIENT_ID).strip()


def _request_json(url: str, data: dict[str, str] | None = None,
                  token: str | None = None) -> dict[str, Any]:
    headers = {"Accept": "application/json", "User-Agent": "ROOTXAKSHIT"}
    if data is not None:
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    if token:
        headers["Authorization"] = f"Bearer {token}"
        headers["X-GitHub-Api-Version"] = "2022-11-28"
    body = urllib.parse.urlencode(data).encode("utf-8") if data is not None else None
    request = urllib.request.Request(url, data=body, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=20) as response:
            payload = response.read()
    except urllib.error.HTTPError as exc:
        detail = "GitHub rejected the request"
        try:
            parsed = json.loads(exc.read().decode("utf-8"))
            detail = str(parsed.get("message") or parsed.get("error") or detail)
        except (ValueError, UnicodeDecodeError):
            pass
        raise AgxError(f"GitHub request failed (HTTP {exc.code}): {detail}") from exc
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        raise AgxError(f"Could not reach GitHub: {getattr(exc, 'reason', str(exc))}") from exc
    try:
        result = json.loads(payload.decode("utf-8"))
    except (ValueError, UnicodeDecodeError) as exc:
        raise AgxError("GitHub returned an unreadable response.") from exc
    if not isinstance(result, dict):
        raise AgxError("GitHub returned an unexpected response.")
    return result


def _read() -> dict[str, Any] | None:
    if AUTH_FILE.is_symlink():
        raise AgxError(f"Refusing to read a symlinked GitHub credential file: {AUTH_FILE}")
    if not AUTH_FILE.exists():
        return None
    try:
        data = json.loads(AUTH_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AgxError(f"Cannot read GitHub credentials {AUTH_FILE}: {exc}") from exc
    if not isinstance(data, dict) or not isinstance(data.get("access_token"), str):
        raise AgxError(f"Invalid GitHub credential file: {AUTH_FILE}. Run 'agx github logout' and log in again.")
    return data


def _write(data: dict[str, Any]) -> None:
    AUTH_FILE.parent.mkdir(parents=True, exist_ok=True)
    temporary = AUTH_FILE.with_name(AUTH_FILE.name + ".tmp")
    try:
        temporary.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
        os.chmod(temporary, 0o600)
        temporary.replace(AUTH_FILE)
        os.chmod(AUTH_FILE, 0o600)
    except OSError as exc:
        temporary.unlink(missing_ok=True)
        raise AgxError(f"Cannot securely save GitHub credentials: {exc}") from exc


def request_device_code(client_id: str) -> dict[str, Any]:
    if not isinstance(client_id, str) or not client_id.strip() or any(ch.isspace() for ch in client_id):
        raise AgxError("Set a valid GitHub App Client ID with AGX_GITHUB_CLIENT_ID or --client-id.")
    result = _request_json(DEVICE_CODE_URL, {"client_id": client_id.strip(), "scope": "offline_access"})
    required = ("device_code", "user_code", "verification_uri", "expires_in", "interval")
    if any(key not in result for key in required):
        raise AgxError(f"GitHub device authorization failed: {result.get('error_description') or result.get('error') or 'incomplete response'}")
    return result


def poll_for_token(client_id: str, device: dict[str, Any]) -> dict[str, Any]:
    interval = max(1, int(device.get("interval", 5)))
    deadline = time.monotonic() + max(1, int(device.get("expires_in", 900)))
    while time.monotonic() < deadline:
        time.sleep(min(interval, max(0, deadline - time.monotonic())))
        if time.monotonic() >= deadline:
            break
        result = _request_json(TOKEN_URL, {
            "client_id": client_id, "device_code": str(device["device_code"]),
            "grant_type": DEVICE_GRANT,
        })
        error = result.get("error")
        if not error and result.get("access_token"):
            return result
        if error == "authorization_pending":
            continue
        if error == "slow_down":
            interval = max(interval + 5, int(result.get("interval", interval + 5)))
            continue
        if error == "access_denied":
            raise AgxError("GitHub authorization was cancelled.")
        if error in ("expired_token", "token_expired"):
            raise AgxError("GitHub device code expired. Run 'agx github login' to start again.")
        if error == "incorrect_client_credentials":
            raise AgxError("GitHub rejected the Client ID. Check AGX_GITHUB_CLIENT_ID.")
        if error == "device_flow_disabled":
            raise AgxError("Device Flow is disabled for this GitHub App. Enable it in the app settings.")
        raise AgxError(f"GitHub device authorization failed: {error or result.get('error_description') or 'unknown error'}")
    raise AgxError("GitHub login timed out after the device code expired. Run 'agx github login' again.")


def _store_verified_token(token_data: dict[str, Any], method: str,
                          client_id: str | None = None) -> dict[str, Any]:
    access_token = token_data.get("access_token")
    if not isinstance(access_token, str) or not access_token:
        raise AgxError("GitHub did not return an access token.")
    user = _request_json(API_USER_URL, token=access_token)
    login = user.get("login")
    if not isinstance(login, str) or not login:
        raise AgxError("GitHub authenticated, but did not return a valid account identity.")
    now = int(time.time())
    record: dict[str, Any] = {
        "access_token": access_token, "auth_method": method, "login": login,
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    if client_id:
        record["client_id"] = client_id
    if isinstance(token_data.get("refresh_token"), str):
        record["refresh_token"] = token_data["refresh_token"]
    if isinstance(token_data.get("expires_in"), (int, float)):
        record["expires_at"] = now + int(token_data["expires_in"])
    if isinstance(token_data.get("refresh_token_expires_in"), (int, float)):
        record["refresh_expires_at"] = now + int(token_data["refresh_token_expires_in"])
    _write(record)
    return {"login": login, "auth_method": method, "expires_at": record.get("expires_at")}


def login_with_device_token(client_id: str, token_data: dict[str, Any]) -> dict[str, Any]:
    return _store_verified_token(token_data, "device", client_id)


def login_with_pat(token: str) -> dict[str, Any]:
    if not isinstance(token, str) or not token.strip():
        raise AgxError("A non-empty GitHub Personal Access Token is required.")
    return _store_verified_token({"access_token": token.strip()}, "pat")


def _refresh(record: dict[str, Any]) -> dict[str, Any]:
    refresh_token, client_id = record.get("refresh_token"), record.get("client_id")
    if not refresh_token or not client_id:
        raise AgxError("GitHub access token expired. Run 'agx github login' again.")
    if record.get("refresh_expires_at") and int(record["refresh_expires_at"]) <= int(time.time()):
        raise AgxError("GitHub refresh token expired. Run 'agx github login' again.")
    result = _request_json(TOKEN_URL, {
        "client_id": str(client_id), "grant_type": "refresh_token",
        "refresh_token": str(refresh_token),
    })
    if result.get("error") or not result.get("access_token"):
        raise AgxError("Could not refresh GitHub login. Run 'agx github login' again.")
    now = int(time.time())
    record["access_token"] = result["access_token"]
    if result.get("refresh_token"):
        record["refresh_token"] = result["refresh_token"]
    if isinstance(result.get("expires_in"), (int, float)):
        record["expires_at"] = now + int(result["expires_in"])
    if isinstance(result.get("refresh_token_expires_in"), (int, float)):
        record["refresh_expires_at"] = now + int(result["refresh_token_expires_in"])
    _write(record)
    return record


def get_access_token() -> str:
    record = _read()
    if not record:
        raise AgxError("GitHub is not connected. Run 'agx github login'.")
    if record.get("expires_at") and int(record["expires_at"]) <= int(time.time()) + 60:
        record = _refresh(record)
    return str(record["access_token"])


def status() -> dict[str, Any]:
    record = _read()
    if not record:
        raise AgxError("GitHub is not connected. Run 'agx github login'.")
    token = get_access_token()
    # Re-read after get_access_token: it may have refreshed and rotated credentials.
    record = _read() or record
    user = _request_json(API_USER_URL, token=token)
    login = user.get("login")
    if not isinstance(login, str):
        raise AgxError("GitHub account could not be verified. Run 'agx github login' again.")
    record["login"] = login
    _write(record)
    return {"login": login, "auth_method": record.get("auth_method", "unknown"),
            "expires_at": record.get("expires_at")}


def logout() -> bool:
    if AUTH_FILE.is_symlink():
        raise AgxError(f"Refusing to delete a symlinked credential file: {AUTH_FILE}")
    if not AUTH_FILE.exists():
        return False
    try:
        AUTH_FILE.unlink()
    except OSError as exc:
        raise AgxError(f"Cannot remove GitHub credentials: {exc}") from exc
    return True
