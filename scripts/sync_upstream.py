#!/usr/bin/env python3
"""Synchronize the complete R Graph Gallery working tree into this skill."""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath


DEFAULT_REPO = "https://github.com/holtzy/R-graph-gallery.git"
DEFAULT_BRANCH = "master"
WINDOWS_INVALID_CHARS = '<>:"\\|?*'
WINDOWS_RESERVED_NAMES = {
    "CON",
    "PRN",
    "AUX",
    "NUL",
    *(f"COM{number}" for number in range(1, 10)),
    *(f"LPT{number}" for number in range(1, 10)),
}


def _git(*args: str, cwd: Path | None = None) -> str:
    try:
        result = subprocess.run(
            ["git", *args],
            cwd=cwd,
            check=True,
            capture_output=True,
            text=True,
        )
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or str(exc)).strip()
        command = "git " + " ".join(args)
        raise RuntimeError(f"Git command failed: {command}\n{detail}") from exc
    return result.stdout.strip()


def validate_checkout(checkout: Path) -> str:
    """Return the checkout commit SHA after validating required provenance."""
    checkout = checkout.resolve()
    try:
        _git("cat-file", "-e", "HEAD:LICENSE", cwd=checkout)
    except RuntimeError as exc:
        raise ValueError("Upstream Git tree is missing LICENSE") from exc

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


def _sanitize_component(component: str) -> str:
    encoded = "".join(
        f"%{ord(char):02X}"
        if ord(char) < 32 or char in WINDOWS_INVALID_CHARS
        else char
        for char in component
    )
    while encoded.endswith(".") or encoded.endswith(" "):
        char = encoded[-1]
        encoded = encoded[:-1] + f"%{ord(char):02X}"
    if encoded.split(".", 1)[0].upper() in WINDOWS_RESERVED_NAMES:
        encoded = "%5F" + encoded
    return encoded


def sanitize_git_path(path: str) -> str:
    """Make a Git tree path representable on Windows without dropping files."""
    pure_path = PurePosixPath(path)
    if pure_path.is_absolute() or ".." in pure_path.parts:
        raise ValueError(f"Unsafe Git tree path: {path!r}")
    return PurePosixPath(*(_sanitize_component(part) for part in pure_path.parts)).as_posix()


def _list_git_blobs(checkout: Path) -> list[tuple[str, str, str]]:
    try:
        result = subprocess.run(
            ["git", "ls-tree", "-rz", "--full-tree", "HEAD"],
            cwd=checkout,
            check=True,
            capture_output=True,
        )
    except subprocess.CalledProcessError as exc:
        detail = (exc.stderr or exc.stdout or b"").decode(
            "utf-8", errors="replace"
        ).strip()
        raise RuntimeError(f"Git ls-tree failed: {detail}") from exc

    blobs: list[tuple[str, str, str]] = []
    for entry in result.stdout.split(b"\0"):
        if not entry:
            continue
        metadata, raw_path = entry.split(b"\t", 1)
        mode, object_type, object_id = metadata.split(b" ", 2)
        if object_type != b"blob":
            raise ValueError(
                f"Unsupported Git tree entry type: {object_type.decode(errors='replace')}"
            )
        blobs.append(
            (
                mode.decode("ascii"),
                object_id.decode("ascii"),
                raw_path.decode("utf-8", errors="surrogateescape"),
            )
        )
    return blobs


def _read_exact(stream, size: int) -> bytes:
    chunks = bytearray()
    while len(chunks) < size:
        chunk = stream.read(size - len(chunks))
        if not chunk:
            raise EOFError(f"Git cat-file ended after {len(chunks)} of {size} bytes")
        chunks.extend(chunk)
    return bytes(chunks)


def export_git_tree(checkout: Path, destination: Path) -> tuple[dict[str, str], int]:
    """Materialize HEAD blobs without asking Git to create Windows paths."""
    checkout = checkout.resolve()
    destination = destination.resolve()
    if destination.exists():
        raise FileExistsError(f"Destination already exists: {destination}")
    destination.mkdir(parents=True)
    rewrites: dict[str, str] = {}
    exported_paths = 0

    blobs = _list_git_blobs(checkout)
    process = subprocess.Popen(
        ["git", "cat-file", "--batch"],
        cwd=checkout,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert process.stdin is not None
    assert process.stdout is not None
    assert process.stderr is not None
    try:
        for mode, object_id, original_name in blobs:
            safe_name = sanitize_git_path(original_name)
            if safe_name != original_name:
                rewrites[original_name] = safe_name
            target = (destination / Path(*PurePosixPath(safe_name).parts)).resolve()
            if not target.is_relative_to(destination):
                raise ValueError(f"Git path escaped destination: {original_name!r}")

            process.stdin.write(object_id.encode("ascii") + b"\n")
            process.stdin.flush()
            header = process.stdout.readline().rstrip(b"\n")
            header_parts = header.split(b" ")
            if len(header_parts) != 3 or header_parts[1] != b"blob":
                raise ValueError(f"Unexpected git cat-file header: {header!r}")
            size = int(header_parts[2])
            data = _read_exact(process.stdout, size)
            if process.stdout.read(1) != b"\n":
                raise ValueError(f"Missing cat-file record terminator for {original_name}")

            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
            if mode == "100755":
                target.chmod(target.stat().st_mode | 0o111)
            exported_paths += 1
        process.stdin.close()
    except Exception:
        process.kill()
        process.wait()
        if process.stdin and not process.stdin.closed:
            process.stdin.close()
        process.stdout.close()
        process.stderr.close()
        raise

    stderr = process.stderr.read().decode("utf-8", errors="replace").strip()
    return_code = process.wait()
    process.stdout.close()
    process.stderr.close()
    if return_code:
        raise RuntimeError(f"Git cat-file failed with exit code {return_code}: {stderr}")
    return rewrites, exported_paths


def _temporary_sibling(parent: Path, marker: str) -> Path:
    if marker not in {"s", "b"}:
        raise ValueError(f"Unsupported temporary path marker: {marker}")
    parent = parent.resolve()
    for _ in range(10):
        candidate = parent / f".{marker}-{uuid.uuid4().hex[:8]}"
        if not candidate.exists():
            return candidate
    raise FileExistsError(f"Could not allocate a temporary path under {parent}")


def _replace_vendor_tree(staging: Path, destination: Path) -> None:
    assets_dir = destination.parent.resolve()
    if staging.parent.resolve() != assets_dir:
        raise ValueError("Staging and destination must share the skill assets directory")

    backup = _temporary_sibling(assets_dir, "b")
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

    staging = _temporary_sibling(assets_dir, "s")
    try:
        with tempfile.TemporaryDirectory(prefix="r-graph-gallery-sync-") as raw_temp:
            checkout = Path(raw_temp) / "checkout"
            _git(
                "clone",
                "--depth",
                "1",
                "--branch",
                branch,
                "--no-checkout",
                repo_url,
                str(checkout),
            )
            commit_sha = validate_checkout(checkout)
            origin = _git("remote", "get-url", "origin", cwd=checkout)
            if origin.rstrip("/") != repo_url.rstrip("/"):
                raise ValueError(f"Unexpected upstream origin: {origin}")
            path_rewrites, exported_paths = export_git_tree(checkout, staging)

        if not (staging / "LICENSE").is_file():
            raise ValueError("Staged upstream copy is missing LICENSE")
        _replace_vendor_tree(staging, destination)

        metadata = {
            "branch": branch,
            "commit_sha": commit_sha,
            "exported_paths": exported_paths,
            "path_rewrites": path_rewrites,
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
                    os.fspath(Path(sys.executable)),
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
