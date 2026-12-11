import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import projects
from agx.errors import ProjectError


class ProjectTests(unittest.TestCase):
    def test_add_use_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            work.mkdir()
            registry = root / "projects.json"
            registry.write_text("{}", encoding="utf-8")
            with patch.object(projects, "PROJECTS", registry):
                self.assertEqual(projects.add("demo", str(work)), work)
                self.assertEqual(projects.use("demo"), work)
                projects.remove("demo")
                self.assertEqual(projects.all_projects(), {})

    def test_missing_project_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = Path(tmp) / "projects.json"
            registry.write_text("{}", encoding="utf-8")
            with patch.object(projects, "PROJECTS", registry):
                with self.assertRaises(ProjectError):
                    projects.use("missing")

    def test_scan_is_bounded_and_ignores_dependency_folders(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            work = root / "work"
            work.mkdir()
            (work / "main.py").write_text("print('hello')", encoding="utf-8")
            (work / "node_modules").mkdir()
            (work / "node_modules" / "hidden.js").write_text("", encoding="utf-8")
            registry = root / "projects.json"
            registry.write_text('{"demo": "' + str(work) + '"}', encoding="utf-8")
            with patch.object(projects, "PROJECTS", registry):
                result = projects.scan("demo")
            self.assertEqual(result["files"], 1)
            self.assertEqual(result["shown"], ["main.py"])


if __name__ == "__main__":
    unittest.main()
