import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import plugins
from agx.errors import AgxError


class PluginTests(unittest.TestCase):
    def test_install_show_list_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(plugins, "PLUGIN_HOME", Path(tmp) / "plugins"):
                path = plugins.install("python-pro")
                self.assertTrue((path / "SKILL.md").is_file())
                self.assertIn("senior Python engineer", plugins.show("python-pro")[1])
                self.assertEqual(plugins.installed()[0][0], "python-pro")
                plugins.remove("python-pro")
                self.assertEqual(plugins.installed(), [])

    def test_unknown_plugin_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(plugins, "PLUGIN_HOME", Path(tmp) / "plugins"):
                with self.assertRaises(AgxError):
                    plugins.install("not-real")

    def test_invalid_slug_rejected(self):
        with self.assertRaises(AgxError):
            plugins.install("../outside")


if __name__ == "__main__":
    unittest.main()
