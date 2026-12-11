import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import config
from agx.errors import ConfigError


class ConfigTests(unittest.TestCase):
    def _isolated_config(self, root):
        home = Path(root) / "home"
        return patch.multiple(
            config,
            HOME=home,
            CONFIG=home / "config.json",
            PROJECTS=home / "projects.json",
            NOTES=home / "notes.json",
        )

    def test_invalid_json_is_actionable(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "broken.json"
            target.write_text("{oops", encoding="utf-8")
            with self._isolated_config(tmp):
                with self.assertRaises(ConfigError):
                    config.load(target, {})

    def test_atomic_save_roundtrip(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "data.json"
            with self._isolated_config(tmp):
                config.save(target, {"ok": True})
                self.assertEqual(json.loads(target.read_text()), {"ok": True})


if __name__ == "__main__":
    unittest.main()
