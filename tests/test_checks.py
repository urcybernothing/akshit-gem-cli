import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import checks
from agx.errors import AgxError


class ProjectCheckTests(unittest.TestCase):
    def test_detects_python_unittest_without_installing(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "tests").mkdir()
            with patch.object(checks, "_module_available", return_value=False):
                found = checks.discover_checks(root)
            self.assertEqual(found[0]["name"], "Python tests (unittest)")
            self.assertIn("unittest", found[0]["command"])

    def test_detects_node_test_script_and_lockfile_manager(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text('{"scripts":{"test":"vitest run"}}')
            (root / "pnpm-lock.yaml").write_text("")
            found = checks.discover_checks(root)
            self.assertEqual(found[0]["name"], "Node.js tests")
            self.assertEqual(found[0]["command"][0], "pnpm")

    def test_detects_go_and_rust_tests(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module example")
            (root / "Cargo.toml").write_text("[package]")
            found = checks.discover_checks(root)
            self.assertEqual({item["name"] for item in found}, {"Go tests", "Rust tests"})

    @patch("agx.checks.shutil.which", return_value="/usr/bin/go")
    @patch("agx.checks.subprocess.run")
    def test_dry_run_never_executes_commands(self, run, _which):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module example")
            result = checks.run_checks(root, dry_run=True)
            run.assert_not_called()
            self.assertEqual(result["results"][0]["status"], "planned")

    @patch("agx.checks.shutil.which", return_value="/usr/bin/go")
    @patch("agx.checks.subprocess.run")
    def test_returns_failure_when_test_command_fails(self, run, _which):
        class Proc:
            returncode = 2
        run.return_value = Proc()
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "go.mod").write_text("module example")
            result = checks.run_checks(root)
            self.assertEqual(result["results"][0]["status"], "failed")

    def test_no_tests_is_a_valid_empty_result(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = checks.run_checks(Path(tmp))
            self.assertEqual(result["results"], [])

    def test_rejects_missing_project_directory(self):
        with self.assertRaises((AgxError, FileNotFoundError)):
            checks.run_checks(Path("/path/that/does/not/exist/agx-check-test"))


if __name__ == "__main__":
    unittest.main()
