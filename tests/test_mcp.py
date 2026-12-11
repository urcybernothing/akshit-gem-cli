import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import mcp
from agx.errors import AgxError


class McpRegistryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.registry = self.root / "mcp-servers.json"
        self.patch_registry = patch.object(mcp, "REGISTRY", self.registry)
        self.patch_registry.start()
        self.addCleanup(self.patch_registry.stop)

    def test_add_list_show_remove_and_private_permissions(self):
        mcp.add("github", "npx", ["-y", "@modelcontextprotocol/server-github"], ["GITHUB_TOKEN"])
        self.assertEqual(mcp.all_servers()["github"]["command"], "npx")
        self.assertEqual(mcp.show("github")["env_vars"], ["GITHUB_TOKEN"])
        self.assertEqual(self.registry.stat().st_mode & 0o777, 0o600)
        mcp.remove("github")
        self.assertEqual(mcp.all_servers(), {})

    def test_rejects_invalid_names_and_env_keys(self):
        with self.assertRaises(AgxError):
            mcp.add("../bad", "npx")
        with self.assertRaises(AgxError):
            mcp.add("valid", "npx", env_vars=["BAD-NAME"])

    def test_duplicate_is_rejected(self):
        mcp.add("server", "python")
        with self.assertRaises(AgxError):
            mcp.add("server", "node")

    def test_export_merges_existing_config_and_uses_env_references(self):
        project = self.root / "project"
        project.mkdir()
        target = project / ".mcp.json"
        target.write_text(json.dumps({"custom": True, "mcpServers": {"existing": {"command": "echo"}}}))
        mcp.add("github", "npx", ["-y", "github-server"], ["GITHUB_TOKEN"])
        result = mcp.export("claude", project)
        data = json.loads(result.read_text())
        self.assertTrue(data["custom"])
        self.assertIn("existing", data["mcpServers"])
        self.assertEqual(data["mcpServers"]["github"]["env"]["GITHUB_TOKEN"], "$GITHUB_TOKEN")

    def test_gemini_export_is_untrusted_by_default(self):
        project = self.root / "project"
        project.mkdir()
        mcp.add("safe", "python")
        result = mcp.export("gemini", project)
        data = json.loads(result.read_text())
        self.assertFalse(data["mcpServers"]["safe"]["trust"])

    def test_export_rejects_invalid_existing_json_without_overwriting(self):
        project = self.root / "project"
        project.mkdir()
        target = project / ".mcp.json"
        target.write_text("{broken")
        mcp.add("safe", "python")
        with self.assertRaises(AgxError):
            mcp.export("claude", project)
        self.assertEqual(target.read_text(), "{broken")


if __name__ == "__main__":
    unittest.main()
