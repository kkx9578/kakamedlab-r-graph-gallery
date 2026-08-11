import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from sync_upstream import copy_worktree, validate_checkout  # noqa: E402


class SyncUpstreamTests(unittest.TestCase):
    def test_validate_checkout_rejects_missing_license(self):
        with tempfile.TemporaryDirectory() as raw:
            checkout = Path(raw)
            subprocess.run(
                ["git", "init", str(checkout)],
                check=True,
                capture_output=True,
                text=True,
            )

            with self.assertRaisesRegex(ValueError, "LICENSE"):
                validate_checkout(checkout)

    def test_copy_worktree_excludes_git(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            source = root / "source"
            destination = root / "destination"
            (source / ".git").mkdir(parents=True)
            (source / "LICENSE").write_text("MIT", encoding="utf-8")
            (source / "example.Rmd").write_text("plot(1:3)", encoding="utf-8")

            copy_worktree(source, destination)

            self.assertTrue((destination / "LICENSE").exists())
            self.assertTrue((destination / "example.Rmd").exists())
            self.assertFalse((destination / ".git").exists())


if __name__ == "__main__":
    unittest.main()
