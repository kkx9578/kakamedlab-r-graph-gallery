import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(SKILL_ROOT / "scripts"))

from sync_upstream import (  # noqa: E402
    _git,
    _temporary_sibling,
    copy_worktree,
    export_git_tree,
    sanitize_git_path,
    validate_checkout,
)


class SyncUpstreamTests(unittest.TestCase):
    def test_temporary_sibling_name_keeps_windows_paths_short(self):
        with tempfile.TemporaryDirectory() as raw:
            assets_dir = Path(raw) / "assets"
            assets_dir.mkdir()
            staging = _temporary_sibling(assets_dir, "s")
            backup = _temporary_sibling(assets_dir, "b")

            self.assertEqual(staging.parent, assets_dir.resolve())
            self.assertEqual(backup.parent, assets_dir.resolve())
            self.assertLessEqual(len(staging.name), 11)
            self.assertLessEqual(len(backup.name), 11)

    def test_git_failure_includes_stderr(self):
        with tempfile.TemporaryDirectory() as raw:
            with self.assertRaisesRegex(RuntimeError, "Git command failed"):
                _git("rev-parse", "HEAD", cwd=Path(raw))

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

    def test_validate_checkout_accepts_license_from_git_object(self):
        with tempfile.TemporaryDirectory() as raw:
            checkout = Path(raw)
            subprocess.run(["git", "init", str(checkout)], check=True, capture_output=True)
            subprocess.run(
                ["git", "-C", str(checkout), "config", "user.name", "Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(checkout), "config", "user.email", "test@local.invalid"],
                check=True,
            )
            license_path = checkout / "LICENSE"
            license_path.write_text("MIT License", encoding="utf-8")
            subprocess.run(["git", "-C", str(checkout), "add", "LICENSE"], check=True)
            subprocess.run(
                ["git", "-C", str(checkout), "commit", "-m", "license"],
                check=True,
                capture_output=True,
            )
            expected = subprocess.run(
                ["git", "-C", str(checkout), "rev-parse", "HEAD"],
                check=True,
                capture_output=True,
                text=True,
            ).stdout.strip()
            license_path.unlink()

            self.assertEqual(validate_checkout(checkout), expected)

    def test_sanitize_git_path_percent_encodes_windows_invalid_characters(self):
        self.assertEqual(
            sanitize_git_path(r"HTML\table95.html"),
            "HTML%5Ctable95.html",
        )
        self.assertEqual(
            sanitize_git_path("OLD_GALLERY_RSCRIPT/*R"),
            "OLD_GALLERY_RSCRIPT/%2AR",
        )
        self.assertEqual(sanitize_git_path("277-example.Rmd"), "277-example.Rmd")

    def test_export_git_tree_reads_committed_blobs_without_checkout(self):
        with tempfile.TemporaryDirectory() as raw:
            root = Path(raw)
            checkout = root / "checkout"
            destination = root / "destination"
            subprocess.run(["git", "init", str(checkout)], check=True, capture_output=True)
            subprocess.run(
                ["git", "-C", str(checkout), "config", "user.name", "Test"],
                check=True,
            )
            subprocess.run(
                ["git", "-C", str(checkout), "config", "user.email", "test@local.invalid"],
                check=True,
            )
            (checkout / "LICENSE").write_text("MIT License", encoding="utf-8")
            (checkout / "example.Rmd").write_text("plot(1:3)", encoding="utf-8")
            subprocess.run(["git", "-C", str(checkout), "add", "."], check=True)
            subprocess.run(
                ["git", "-C", str(checkout), "commit", "-m", "example"],
                check=True,
                capture_output=True,
            )
            (checkout / "LICENSE").unlink()
            (checkout / "example.Rmd").unlink()

            rewrites, count = export_git_tree(checkout, destination)

            self.assertEqual(rewrites, {})
            self.assertEqual(count, 2)
            self.assertEqual(
                (destination / "example.Rmd").read_text(encoding="utf-8"),
                "plot(1:3)",
            )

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
