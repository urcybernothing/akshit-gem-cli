import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import projects
from agx.errors import ProjectError


class ProjectTests(unittest.TestCase):
    def test_add_use_remove(self):
        with tempfile.TemporaryDirectory() as tmp:
            registry = Path(tmp) / "projects.json"
            with patch.object(projects, "PROJECTS", registry):
                projects.add("demo", tmp)
                self.assertEqual(projects.use("demo"), Path(tmp))
                projects.remove("demo")
                self.assertEqual(projects.all_projects(), {})

    def test_missing_project_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(projects, "PROJECTS", Path(tmp) / "projects.json"):
                with self.assertRaises(ProjectError):
                    projects.use("missing")


if __name__ == "__main__":
    unittest.main()
