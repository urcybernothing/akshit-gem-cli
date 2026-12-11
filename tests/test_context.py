import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import context


class ContextTests(unittest.TestCase):
    def test_reads_supported_project_instruction_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "AGX.md").write_text("Project rules", encoding="utf-8")
            (root / "CLAUDE.md").write_text("Claude rules", encoding="utf-8")
            text, sources = context.build(root)
            self.assertIn("Project rules", text)
            self.assertIn("Claude rules", text)
            self.assertEqual(sources, ["AGX.md", "CLAUDE.md"])

    def test_ignores_symlinked_instruction_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            outside = root / "outside.md"
            outside.write_text("outside", encoding="utf-8")
            (root / "AGX.md").symlink_to(outside)
            text, sources = context.build(root)
            self.assertEqual(text, "")
            self.assertEqual(sources, [])

    def test_injects_explicit_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with patch("agx.context.show", return_value=("my-skill", "Be careful")):
                text, sources = context.build(root, ["my-skill"])
            self.assertIn("Be careful", text)
            self.assertEqual(sources, ["skill:my-skill"])


if __name__ == "__main__":
    unittest.main()
