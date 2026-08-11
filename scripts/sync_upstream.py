#!/usr/bin/env python3
"""Synchronize the complete R Graph Gallery working tree into this skill."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path


DEFAULT_REPO = "https://github.com/holtzy/R-graph-gallery.git"
DEFAULT_BRANCH = "master"


def _git(*args: str, cwd: Path | None = None) -> str:
    result = subprocess.run(
        ["git", *args],
        cwd=cwd,
        check=True,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip()


def validate_checkout(checkout: Path) -> str:
    """Return the checkout commit SHA after validating required provenance."""
    checkout = checkout.resolve()
    license_path = checkout / "LICENSE"
    if not license_path.is_file():
        raise ValueError(f"Upstream checkout is missing LICENSE: {license_path}")

    commit_sha = _git("rev-parse", "HEAD", cwd=checkout)
    if len(commit_sha) != 40 or any(char not in "0123456789abcdef" for char in commit_sha):
        raise ValueError(f"Invalid upstream commit SHA: {commit_sha!r}")
    return commit_sha


def copy_worktree(source: Path, destination: Path) -> None:
    """Copy a Git working tree while excluding repository history."""
    source = source.resolve()
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Destination already exists: {destination}")
    shutil.copytree(source, destination, ignore=shutil.ignore_patterns(".git"))


def _replace_vendor_tree(staging: Path, destination: Path) -> None:
    assets_dir = destination.parent.resolve()
    if staging.parent.resolve() != assets_dir:
        raise ValueError("Staging and destination must share the skill assets directory")

    backup = assets_dir / f".{destination.name}.backup-{uuid.uuid4().hex}"
    had_destination = destination.exists()
    if had_destination:
        destination.rename(backup)

    try:
        staging.rename(destination)
    except Exception:
        if had_destination and backup.exists() and not destination.exists():
            backup.rename(destination)
        raise
    else:
        if backup.exists():
            shutil.rmtree(backup)


def sync(
    repo_url: str = DEFAULT_REPO,
    branch: str = DEFAULT_BRANCH,
    skill_root: Path | None = None,
) -> dict[str, str]:
    """Clone, validate, and install the complete upstream working tree."""
    if skill_root is None:
        skill_root = Path(__file__).resolve().parents[1]
    skill_root = skill_root.resolve()
    assets_dir = (skill_root / "assets").resolve()
    references_dir = (skill_root / "references").resolve()
    assets_dir.mkdir(parents=True, exist_ok=True)
    references_dir.mkdir(parents=True, exist_ok=True)

    destination = (assets_dir / "R-graph-gallery").resolve()
    if destination.parent != assets_dir:
        raise ValueError("Vendor destination escaped the skill assets directory")

    staging = assets_dir / f".{destination.name}.staging-{uuid.uuid4().hex}"
    try:
        with tempfile.TemporaryDirectory(prefix="r-graph-gallery-sync-") as raw_temp:
            checkout = Path(raw_temp) / "checkout"
            _git(
                "clone",
                "--depth",
                "1",
                "--branch",
                branch,
                repo_url,
                str(checkout),
            )
            commit_sha = validate_checkout(checkout)
            origin = _git("remote", "get-url", "origin", cwd=checkout)
            if origin.rstrip("/") != repo_url.rstrip("/"):
                raise ValueError(f"Unexpected upstream origin: {origin}")
            copy_worktree(checkout, staging)

        if not (staging / "LICENSE").is_file():
            raise ValueError("Staged upstream copy is missing LICENSE")
        _replace_vendor_tree(staging, destination)

        metadata = {
            "branch": branch,
            "commit_sha": commit_sha,
            "repo_url": repo_url,
            "synced_at": datetime.now(timezone.utc).isoformat(),
        }
        metadata_path = references_dir / "upstream.json"
        temp_metadata = references_dir / ".upstream.json.tmp"
        temp_metadata.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        os.replace(temp_metadata, metadata_path)

        build_index = skill_root / "scripts" / "build_index.py"
        if build_index.is_file():
            subprocess.run(
                [
                    os.fspath(Path(os.sys.executable)),
                    os.fspath(build_index),
                    "--skill-root",
                    os.fspath(skill_root),
                ],
                check=True,
            )
        return metadata
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Vendor the complete R Graph Gallery working tree into the skill."
    )
    parser.add_argument("--repo-url", default=DEFAULT_REPO)
    parser.add_argument("--branch", default=DEFAULT_BRANCH)
    parser.add_argument(
        "--skill-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    metadata = sync(args.repo_url, args.branch, args.skill_root)
    print(json.dumps(metadata, ensure_ascii=False, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
