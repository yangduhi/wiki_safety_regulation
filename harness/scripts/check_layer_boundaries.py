#!/usr/bin/env python3
from __future__ import annotations

import argparse
import re
from pathlib import Path

import yaml

EXCLUDE_FILENAMES = {"README.md", "INDEX.md", "LOG.md", ".gitkeep"}
OLD_PATH_PATTERNS = [
    r"wiki/analyses/",
    r"wiki/_archive/analyses/",
    r"\[\[analyses/",
    r"\banalyses/",
]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=Path(__file__).resolve().parents[2])
    return parser.parse_args()


def parse_frontmatter(path: Path) -> dict:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        return {}
    end = text.find("\n---\n", 4)
    if end == -1:
        return {}
    block = text[4:end]
    try:
        payload = yaml.safe_load(block) or {}
    except Exception:
        payload = {}
    return payload if isinstance(payload, dict) else {}


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    errors: list[str] = []

    for path in sorted((root / "wiki").rglob("*.md")):
        if path.name in EXCLUDE_FILENAMES or "_templates" in path.parts:
            continue
        frontmatter = parse_frontmatter(path)
        rel = path.relative_to(root).as_posix()
        if str(frontmatter.get("record_layer") or "") != "knowledge":
            errors.append(f"{rel}: non-knowledge page must not live under wiki/")
        tags = frontmatter.get("tags") or []
        if isinstance(tags, list) and any(str(tag).strip().lower() == "operations" for tag in tags):
            errors.append(f"{rel}: operations-tagged page must not live under wiki/")
        if str(frontmatter.get("id") or "").startswith("operations-"):
            errors.append(f"{rel}: operations-id page must not live under wiki/")

    index_text = (root / "index.md").read_text(encoding="utf-8")
    if "docs/operations/" in index_text:
        errors.append("index.md: operations path leakage detected")

    log_text = (root / "log.md").read_text(encoding="utf-8")
    if "docs/operations/" in log_text:
        errors.append("log.md: operations path leakage detected")

    ops_root = root / "docs" / "operations"
    if ops_root.exists():
        for path in sorted(ops_root.rglob("*.md")):
            if path.name in EXCLUDE_FILENAMES:
                continue
            frontmatter = parse_frontmatter(path)
            rel = path.relative_to(root).as_posix()
            if str(frontmatter.get("record_layer") or "") != "operations":
                errors.append(f"{rel}: non-operations page must not live under docs/operations/")
            text = path.read_text(encoding="utf-8")
            for pattern in OLD_PATH_PATTERNS:
                if re.search(pattern, text):
                    errors.append(f"{rel}: stale knowledge-path reference matched `{pattern}`")

    if errors:
        print("Layer boundary check failed:")
        for error in errors:
            print(f"  - {error}")
        return 1

    print("Layer boundary check passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
