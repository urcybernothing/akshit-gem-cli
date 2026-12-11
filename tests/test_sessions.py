import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from agx import sessions
from agx.errors import AgxError


class SessionTests(unittest.TestCase):
    def test_record_list_and_get(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "sessions.jsonl"
            with patch.object(sessions, "SESSION_FILE", path):
                session_id = sessions.record("codex", "/work", "fix tests", ["python-pro"], 0)
                self.assertEqual(sessions.get(session_id)["prompt"], "fix tests")
                self.assertEqual(sessions.list_sessions()[0]["id"], session_id)
                self.assertEqual(path.stat().st_mode & 0o777, 0o600)

    def test_unknown_session_raises(self):
        with tempfile.TemporaryDirectory() as tmp:
            with patch.object(sessions, "SESSION_FILE", Path(tmp) / "sessions.jsonl"):
                with self.assertRaises(AgxError):
                    sessions.get("missing")


if __name__ == "__main__":
    unittest.main()
