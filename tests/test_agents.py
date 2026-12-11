import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import agents
from agx.errors import AgentError


class AgentTemplateTests(unittest.TestCase):
    def test_valid_template(self):
        self.assertTrue(agents._valid_template(["opencode", "run", "{prompt}"]))

    def test_empty_template_is_invalid(self):
        self.assertFalse(agents._valid_template([]))
        self.assertFalse(agents._valid_template([""]))

    def test_non_string_argument_is_invalid(self):
        self.assertFalse(agents._valid_template(["claude", None]))

    def test_null_byte_is_invalid(self):
        self.assertFalse(agents._valid_template(["bad\x00command"]))

    def test_discover_distinguishes_missing_executable(self):
        with patch.object(agents, "_templates", return_value={"demo": ["missing-agent"]}):
            with patch.object(agents.shutil, "which", return_value=None):
                result = agents.discover()
        self.assertEqual(result, [("demo", None)])

    def test_discover_marks_invalid_template(self):
        with patch.object(agents, "_templates", return_value={"broken": [""]}):
            result = agents.discover()
        self.assertEqual(result, [("broken", None)])

    def test_configure_adds_prompt_placeholder_and_interactive_command(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text('{"agents": {}, "interactive_agents": {}}', encoding="utf-8")
            with patch.object(agents, "CONFIG", config_path), patch.object(agents, "DEFAULT", {}):
                agents.configure("my-agent", "my-agent-cli", ["--model", "fast"])
                import json
                data = json.loads(config_path.read_text(encoding="utf-8"))
                self.assertEqual(data["agents"]["my-agent"], ["my-agent-cli", "--model", "fast", "{prompt}"])
                self.assertEqual(data["interactive_agents"]["my-agent"], ["my-agent-cli"])

    def test_configure_rejects_invalid_executable(self):
        with self.assertRaises(AgentError):
            agents.configure("demo", "bad command")

    def test_set_default_requires_configured_agent(self):
        with tempfile.TemporaryDirectory() as tmp:
            config_path = Path(tmp) / "config.json"
            config_path.write_text('{"agents": {}}', encoding="utf-8")
            with patch.object(agents, "CONFIG", config_path), patch.object(agents, "DEFAULT", {}):
                with self.assertRaises(AgentError):
                    agents.set_default("missing")


if __name__ == "__main__":
    unittest.main()
