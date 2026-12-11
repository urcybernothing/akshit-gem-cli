import unittest
from unittest.mock import patch

from agx import agents


class AgentTemplateTests(unittest.TestCase):
    def test_valid_template(self):
        self.assertTrue(agents._valid_template(["opencode", "run", "{prompt}"]))

    def test_empty_template_is_invalid(self):
        self.assertFalse(agents._valid_template([]))
        self.assertFalse(agents._valid_template([""]))

    def test_non_string_argument_is_invalid(self):
        self.assertFalse(agents._valid_template(["claude", None]))

    def test_null_byte_is_invalid(self):
        self.assertFalse(agents._valid_template(["bad\\x00command"]))

    def test_discover_distinguishes_missing_executable(self):
        with patch.object(agents, "_templates", return_value={"demo": ["missing-agent"]}):
            with patch.object(agents.shutil, "which", return_value=None):
                result = agents.discover()
        self.assertEqual(result, [("demo", None)])

    def test_discover_marks_invalid_template(self):
        with patch.object(agents, "_templates", return_value={"broken": [""]}):
            result = agents.discover()
        self.assertEqual(result, [("broken", None)])


if __name__ == "__main__":
    unittest.main()
