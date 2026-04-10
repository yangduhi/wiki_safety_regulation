#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

import yaml

EXCLUDE_FILENAMES = {".gitkeep"}


@dataclass(frozen=True)
class Entry:
    title: str
    rel: str
    summary: str
    status: str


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


def collect_entries(root: Path) -> dict[str, list[Entry]]:
    ops_root = root / "docs" / "operations"
    grouped: dict[str, list[Entry]] = defaultdict(list)
    for bucket in ("notes", "archive"):
        bucket_root = ops_root / bucket
        if not bucket_root.exists():
            continue
        for path in sorted(bucket_root.rglob("*.md")):
            if path.name in EXCLUDE_FILENAMES:
                continue
            frontmatter = parse_frontmatter(path)
            title = str(frontmatter.get("title") or path.stem.replace("-", " ").title())
            summary = str(frontmatter.get("summary") or "").strip()
            status = str(frontmatter.get("status") or "unknown")
            grouped[bucket.title()].append(
                Entry(
                    title=title,
                    rel=path.relative_to(root).as_posix(),
                    summary=summary,
                    status=status,
                )
            )
    return grouped


def render(root: Path) -> str:
    grouped = collect_entries(root)
    lines = [
        "# Operations Index",
        "",
        "> Auto-generated catalog of management and operations records. These pages are excluded from live knowledge grounding.",
    ]
    for heading in ("Notes", "Archive"):
        lines.extend(["", f"## {heading}", ""])
        entries = grouped.get(heading, [])
        if not entries:
            lines.extend(["_None yet._", ""])
            continue
        for entry in entries:
            suffix = f" - {entry.summary}" if entry.summary else ""
            lines.append(f"- [{entry.title}]({entry.rel}){suffix} (`status: {entry.status}`)")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    out = root / "docs" / "operations" / "INDEX.md"
    out.write_text(render(root), encoding="utf-8")
    print(f"Wrote {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
