#!/usr/bin/env python3
"""Search the local R Graph Gallery index in Chinese or English."""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
from collections.abc import Iterable
from pathlib import Path


FIELD_WEIGHTS = {
    "title": 8,
    "path": 6,
    "packages": 5,
    "functions": 3,
    "keywords": 1,
}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value).casefold()
    value = re.sub(r"[^\w\u4e00-\u9fff]+", " ", value, flags=re.UNICODE)
    return re.sub(r"\s+", " ", value).strip()


def load_aliases(path: Path) -> dict[str, list[str]]:
    aliases = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(aliases, dict):
        raise ValueError("Chart alias file must contain a JSON object")
    return {
        str(key): [str(value) for value in values]
        for key, values in aliases.items()
    }


def _terms(value: str) -> set[str]:
    normalized = normalize(value)
    terms = {normalized} if normalized else set()
    terms.update(part for part in normalized.split() if part)
    return terms


def expand_query(query: str, aliases: dict[str, list[str]]) -> list[str]:
    normalized_query = normalize(query)
    terms = _terms(query)
    for source, expansions in aliases.items():
        if normalize(source) in normalized_query:
            terms.update(_terms(source))
            for expansion in expansions:
                terms.update(_terms(expansion))
    return sorted(terms, key=lambda term: (-len(term), term))


def _field_text(record: dict, field: str) -> str:
    value = record.get(field, "")
    if isinstance(value, list):
        value = " ".join(str(item) for item in value)
    return normalize(str(value))


def search(
    records: Iterable[dict],
    query: str,
    aliases: dict[str, list[str]],
    limit: int = 5,
) -> list[dict]:
    if limit < 1:
        raise ValueError("limit must be at least 1")
    query_terms = expand_query(query, aliases)
    ranked: list[dict] = []

    for record in records:
        score = 0
        for field, weight in FIELD_WEIGHTS.items():
            field_text = _field_text(record, field)
            for term in query_terms:
                if term and term in field_text:
                    multiplier = 2 if " " in term else 1
                    score += weight * multiplier
                    if field_text == term:
                        score += weight
        if score:
            result = dict(record)
            result["score"] = score
            ranked.append(result)

    ranked.sort(
        key=lambda record: (
            -int(record["score"]),
            str(record.get("title", "")).casefold(),
            str(record.get("path", "")).casefold(),
        )
    )
    return ranked[:limit]


def load_records(path: Path) -> list[dict]:
    records = []
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError as exc:
                raise ValueError(f"Invalid JSONL at line {line_number}: {path}") from exc
    return records


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Search local R chart examples.")
    parser.add_argument("query", nargs="+")
    parser.add_argument("--limit", type=int, default=5)
    parser.add_argument("--json", action="store_true", dest="as_json")
    parser.add_argument(
        "--skill-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    skill_root = args.skill_root.resolve()
    aliases = load_aliases(skill_root / "references" / "chart-terms-zh-en.json")
    records = load_records(skill_root / "references" / "gallery-index.jsonl")
    results = search(records, " ".join(args.query), aliases, args.limit)
    upstream_root = skill_root / "assets" / "R-graph-gallery"
    for result in results:
        result["local_path"] = str((upstream_root / result["path"]).resolve())

    if args.as_json:
        print(json.dumps(results, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        for result in results:
            print(f"[{result['score']:>4}] {result['title']}")
            print(f"       {result['local_path']}")
            print(f"       {result['source_url']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
