import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import github_auth
from agx.errors import AgxError


class GitHubAuthTests(unittest.TestCase):
    def test_builtin_client_id_is_used_without_user_configuration(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertEqual(github_auth.resolve_client_id(), github_auth.DEFAULT_CLIENT_ID)

    def test_explicit_client_id_overrides_environment(self):
        with patch.dict("os.environ", {"AGX_GITHUB_CLIENT_ID": "environment-id"}):
            self.assertEqual(github_auth.resolve_client_id("custom-id"), "custom-id")

    def test_environment_client_id_overrides_builtin_default(self):
        with patch.dict("os.environ", {"AGX_GITHUB_CLIENT_ID": "environment-id"}):
            self.assertEqual(github_auth.resolve_client_id(), "environment-id")

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.auth_file = Path(self.tmp.name) / "github-auth.json"
        patcher = patch.object(github_auth, "AUTH_FILE", self.auth_file)
        patcher.start()
        self.addCleanup(patcher.stop)

    @patch("agx.github_auth._request_json")
    def test_device_code_request_uses_offline_access(self, request):
        request.return_value = {"device_code": "device", "user_code": "ABCD-EFGH",
                                "verification_uri": "https://github.com/login/device",
                                "expires_in": 900, "interval": 5}
        result = github_auth.request_device_code("public-client-id")
        self.assertEqual(result["user_code"], "ABCD-EFGH")
        self.assertEqual(request.call_args.args[1]["scope"], "offline_access")

    @patch("agx.github_auth.time.sleep")
    @patch("agx.github_auth.time.monotonic", side_effect=[0, 0, 1, 1, 2, 2, 3])
    @patch("agx.github_auth._request_json")
    def test_device_poll_waits_for_authorization(self, request, _clock, _sleep):
        request.side_effect = [{"error": "authorization_pending"},
                               {"access_token": "access", "refresh_token": "refresh"}]
        result = github_auth.poll_for_token("client", {
            "device_code": "device", "interval": 1, "expires_in": 30})
        self.assertEqual(result["access_token"], "access")
        self.assertEqual(request.call_count, 2)

    @patch("agx.github_auth._request_json")
    def test_pat_login_validates_identity_and_stores_private_file(self, request):
        request.return_value = {"login": "octocat"}
        result = github_auth.login_with_pat("ghp_example")
        self.assertEqual(result["login"], "octocat")
        self.assertEqual(result["auth_method"], "pat")
        self.assertEqual(self.auth_file.stat().st_mode & 0o777, 0o600)
        self.assertNotIn("ghp_example", str(result))

    @patch("agx.github_auth._request_json")
    def test_device_login_stores_refresh_token_without_exposing_it(self, request):
        request.return_value = {"login": "octocat"}
        result = github_auth.login_with_device_token("client", {
            "access_token": "access-secret", "refresh_token": "refresh-secret",
            "expires_in": 1000, "refresh_token_expires_in": 5000})
        self.assertEqual(result["login"], "octocat")
        self.assertNotIn("access-secret", str(result))
        self.assertEqual(self.auth_file.stat().st_mode & 0o777, 0o600)

    @patch("agx.github_auth._request_json")
    def test_expired_device_token_is_refreshed(self, request):
        github_auth._write({"access_token": "old", "refresh_token": "refresh",
                            "client_id": "client", "expires_at": 1, "auth_method": "device"})
        request.return_value = {"access_token": "new", "refresh_token": "rotated",
                                "expires_in": 3600}
        self.assertEqual(github_auth.get_access_token(), "new")
        self.assertEqual(github_auth._read()["refresh_token"], "rotated")

    @patch("agx.github_auth._request_json")
    def test_status_does_not_overwrite_rotated_refresh_token(self, request):
        github_auth._write({"access_token": "old", "refresh_token": "refresh-old",
                            "client_id": "client", "expires_at": 1,
                            "auth_method": "device"})
        request.side_effect = [
            {"access_token": "new", "refresh_token": "refresh-new", "expires_in": 3600},
            {"login": "octocat"},
        ]
        result = github_auth.status()
        self.assertEqual(result["login"], "octocat")
        saved = github_auth._read()
        self.assertEqual(saved["access_token"], "new")
        self.assertEqual(saved["refresh_token"], "refresh-new")

    def test_logout_removes_credentials(self):
        github_auth._write({"access_token": "secret"})
        self.assertTrue(github_auth.logout())
        self.assertFalse(self.auth_file.exists())
        self.assertFalse(github_auth.logout())

    def test_rejects_symlinked_credential_file(self):
        target = Path(self.tmp.name) / "target.json"
        target.write_text('{"access_token":"secret"}')
        self.auth_file.symlink_to(target)
        with self.assertRaises(AgxError):
            github_auth._read()


if __name__ == "__main__":
    unittest.main()
