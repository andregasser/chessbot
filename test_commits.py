import subprocess
import unittest
from pathlib import Path


class CommitMessages(unittest.TestCase):
    def test_messages(self):
        hook = Path(__file__).parent / ".githooks" / "commit-msg"
        for message, valid in [
            ("feat(chat): add more jokes", True),
            ("fix: avoid repeated lines\n\nExplain the change.", True),
            ("refactor(db)!: migrate\n\nBREAKING CHANGE: new format", True),
            ("update readme", False), ("feat: ", False), ("fix(): empty scope", False),
            ("docs:no space", False), ("feat: add\nmissing blank line", False),
        ]:
            with self.subTest(message=message):
                result = subprocess.run([hook], input=message, capture_output=True, text=True)
                self.assertEqual(result.returncode == 0, valid, result.stderr)
