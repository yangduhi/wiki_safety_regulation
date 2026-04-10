#!/usr/bin/env python3
from __future__ import annotations

import argparse
from pathlib import Path

import yaml

EXCLUDE_DIRS = {"_templates"}
EXCLUDE_FILENAMES = {"README.md", ".gitkeep"}
COMMON_REQUIRED = [
    "record_layer",
    "id",
    "type",
    "title",
    "summary",
    "status",
    "created",
    "updated",
    "domains",
    "tags",
    "confidence",
    "review_required",
]
STATUS_VALUES = {"draft", "reviewed", "superseded", "archived"}
CONFIDENCE_VALUES = {"low", "medium", "high"}
TYPE_REQUIRED_KEYS = {
    "source-summary": ["source_files", "source_hashes"],
    "claim": [
        "claim_status",
        "normative_strength",
        "jurisdiction",
        "source_language",
        "clause_path",
        "same_as",
        "related_claims",
    ],
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=Path(__file__).resolve().parents[2])
    return parser.parse_args()


def load_taxonomy(root: Path) -> dict[str, list[str]]:
    payload = yaml.safe_load((root / "configs" / "wiki" / "taxonomy.yaml").read_text(encoding="utf-8")) or {}
    types = payload.get("types", {})
    return {
        page_type: [str(item) for item in config.get("required_headings", [])]
        for page_type, config in types.items()
    }


def parse_frontmatter(path: Path) -> tuple[dict, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}, text
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}, text
    block = text[4:end]
    body = text[end + 5 :]
    try:
        payload = yaml.safe_load(block) or {}
    except Exception:
        payload = {}
    return payload if isinstance(payload, dict) else {}, body


def iter_pages(root: Path):
    wiki_root = root / "wiki"
    for path in sorted(wiki_root.rglob("*.md")):
        rel = path.relative_to(wiki_root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.name in EXCLUDE_FILENAMES:
            continue
        yield path


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    type_headings = load_taxonomy(root)
    errors: list[str] = []

    for path in iter_pages(root):
        frontmatter, body = parse_frontmatter(path)
        rel = path.relative_to(root).as_posix()
        if not frontmatter:
            errors.append(f"{rel}: missing or invalid frontmatter")
            continue

        for key in COMMON_REQUIRED:
            if key not in frontmatter:
                errors.append(f"{rel}: missing frontmatter key `{key}`")

        if str(frontmatter.get("record_layer") or "") != "knowledge":
            errors.append(f"{rel}: `record_layer` must be `knowledge` for wiki pages")

        status = str(frontmatter.get("status") or "")
        if status and status not in STATUS_VALUES:
            errors.append(f"{rel}: invalid status `{status}`")

        confidence = str(frontmatter.get("confidence") or "")
        if confidence and confidence not in CONFIDENCE_VALUES:
            errors.append(f"{rel}: invalid confidence `{confidence}`")

        if "review_required" in frontmatter and not isinstance(frontmatter.get("review_required"), bool):
            errors.append(f"{rel}: `review_required` must be boolean")

        page_type = str(frontmatter.get("type") or "")
        if page_type not in type_headings:
            errors.append(f"{rel}: unknown page type `{page_type}`")
            continue

        for key in TYPE_REQUIRED_KEYS.get(page_type, []):
            if key not in frontmatter:
                errors.append(f"{rel}: missing type-specific frontmatter key `{key}`")

        for heading in type_headings[page_type]:
            if heading not in body:
                errors.append(f"{rel}: missing heading `{heading}`")

    if errors:
        print("Frontmatter check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("Frontmatter check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
