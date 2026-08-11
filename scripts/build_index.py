#!/usr/bin/env python3
"""Build a compact searchable index for the vendored R Graph Gallery."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote


SOURCE_SUFFIXES = {".r", ".rmd", ".qmd", ".html"}
PACKAGE_RE = re.compile(
    r"\b(?:library|require)\s*\(\s*['\"]?([A-Za-z][A-Za-z0-9.]*)",
    re.MULTILINE,
)
FUNCTION_RE = re.compile(
    r"\b(geom_[A-Za-z0-9_]+|ggplot|[A-Za-z][A-Za-z0-9_.]*(?:plot|chart|map|gram))\s*\(",
    re.MULTILINE,
)
YAML_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*$", re.MULTILINE | re.DOTALL)
YAML_TITLE_RE = re.compile(r"^title\s*:\s*(.+?)\s*$", re.MULTILINE | re.IGNORECASE)
HTML_TITLE_RE = re.compile(r"<title[^>]*>(.*?)</title>", re.IGNORECASE | re.DOTALL)
HEADING_RE = re.compile(r"^#\s+(.+?)\s*$", re.MULTILINE)
TAG_RE = re.compile(r"<[^>]+>")


def _read_text(path: Path) -> str:
    return path.read_text(encoding="utf-8", errors="ignore")


def _clean_title(value: str) -> str:
    value = value.strip().strip("'\"")
    value = TAG_RE.sub(" ", value)
    return re.sub(r"\s+", " ", value).strip()


def _extract_title(text: str, path: Path) -> str:
    yaml_match = YAML_RE.search(text)
    if yaml_match:
        title_match = YAML_TITLE_RE.search(yaml_match.group(1))
        if title_match:
            return _clean_title(title_match.group(1))

    html_match = HTML_TITLE_RE.search(text)
    if html_match:
        title = _clean_title(html_match.group(1))
        if title:
            return title

    heading_match = HEADING_RE.search(text)
    if heading_match:
        return _clean_title(heading_match.group(1))

    return re.sub(r"[-_]+", " ", path.stem).strip()


def _source_url(relative_path: Path) -> str:
    if relative_path.parent == Path("."):
        if relative_path.suffix.lower() == ".html":
            page_name = relative_path.name
        else:
            page_name = f"{relative_path.stem}.html"
        return f"https://r-graph-gallery.com/{quote(page_name)}"
    encoded_path = quote(relative_path.as_posix(), safe="/")
    return f"https://github.com/holtzy/R-graph-gallery/blob/master/{encoded_path}"


def extract_record(path: Path, upstream_root: Path) -> dict[str, object]:
    """Extract searchable metadata from one upstream source file."""
    path = path.resolve()
    upstream_root = upstream_root.resolve()
    relative_path = path.relative_to(upstream_root)
    text = _read_text(path)
    title = _extract_title(text, path)
    packages = sorted(set(PACKAGE_RE.findall(text)), key=str.casefold)
    functions = sorted(set(FUNCTION_RE.findall(text)), key=str.casefold)

    keyword_source = " ".join(
        [title, relative_path.stem, *packages, *functions]
    ).casefold()
    keywords = sorted(set(re.findall(r"[a-z0-9]+", keyword_source)))

    return {
        "functions": functions,
        "keywords": keywords,
        "packages": packages,
        "path": relative_path.as_posix(),
        "source_url": _source_url(relative_path),
        "title": title,
    }


def build_index(upstream_root: Path, output_path: Path) -> int:
    """Write a deterministic JSONL index and return its record count."""
    upstream_root = upstream_root.resolve()
    if not upstream_root.is_dir():
        raise FileNotFoundError(f"Upstream tree not found: {upstream_root}")

    source_paths = sorted(
        (
            path
            for path in upstream_root.rglob("*")
            if path.is_file() and path.suffix.casefold() in SOURCE_SUFFIXES
        ),
        key=lambda path: path.relative_to(upstream_root).as_posix().casefold(),
    )
    records = [extract_record(path, upstream_root) for path in source_paths]

    output_path = output_path.resolve()
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temp_path = output_path.with_name(f".{output_path.name}.tmp")
    with temp_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, sort_keys=True) + "\n")
    temp_path.replace(output_path)
    return len(records)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the local gallery JSONL index.")
    parser.add_argument(
        "--skill-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    parser.add_argument("--upstream-root", type=Path)
    parser.add_argument("--output", type=Path)
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    skill_root = args.skill_root.resolve()
    upstream_root = args.upstream_root or skill_root / "assets" / "R-graph-gallery"
    output_path = args.output or skill_root / "references" / "gallery-index.jsonl"
    count = build_index(upstream_root, output_path)
    print(f"Indexed {count} source files into {output_path.resolve()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
