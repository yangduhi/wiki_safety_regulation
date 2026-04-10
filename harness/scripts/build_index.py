#!/usr/bin/env python3
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path

import yaml

EXCLUDE_DIRS = {"_templates"}
EXCLUDE_FILENAMES = {"README.md", ".gitkeep"}
CLAIM_SECTION_NAME = "Claims"
CLAIM_SAMPLE_LIMIT = 30


@dataclass(frozen=True)
class PageEntry:
    title: str
    rel: str
    summary: str
    status: str
    frontmatter: dict


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project-root", default=Path(__file__).resolve().parents[2])
    return parser.parse_args()


def load_taxonomy(root: Path) -> list[tuple[str, str, tuple[str, ...], bool]]:
    payload = yaml.safe_load((root / "configs" / "wiki" / "taxonomy.yaml").read_text(encoding="utf-8")) or {}
    ordered: list[tuple[str, str, tuple[str, ...], bool]] = []
    for page_type, config in (payload.get("types") or {}).items():
        ordered.append(
            (
                page_type,
                str(config.get("index_section") or page_type.title()),
                tuple(str(config.get("dir") or "").split("/")),
                bool(config.get("compact")),
            )
        )
    return ordered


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


def infer_section(rel: Path, ordered_types: list[tuple[str, str, tuple[str, ...], bool]]) -> str:
    parts = rel.parts
    for _, heading, directory, _ in ordered_types:
        if directory and parts[: len(directory)] == directory:
            return heading
    return "Other"


def collect_pages(root: Path, ordered_types: list[tuple[str, str, tuple[str, ...], bool]]) -> dict[str, list[PageEntry]]:
    wiki_root = root / "wiki"
    grouped: dict[str, list[PageEntry]] = defaultdict(list)
    for path in sorted(wiki_root.rglob("*.md")):
        rel = path.relative_to(wiki_root)
        if any(part in EXCLUDE_DIRS for part in rel.parts):
            continue
        if path.name in EXCLUDE_FILENAMES:
            continue
        frontmatter = parse_frontmatter(path)
        if str(frontmatter.get("record_layer") or "knowledge") != "knowledge":
            continue
        title = str(frontmatter.get("title") or path.stem.replace("-", " ").title())
        summary = str(frontmatter.get("summary") or "").strip()
        status = str(frontmatter.get("status") or "unknown")
        heading = infer_section(rel, ordered_types)
        grouped[heading].append(
            PageEntry(
                title=title,
                rel=rel.as_posix(),
                summary=summary,
                status=status,
                frontmatter=frontmatter,
            )
        )
    return grouped


def render_claims(lines: list[str], pages: list[PageEntry]) -> None:
    lines.append(f"- page_count: {len(pages)}")
    by_collection = Counter(
        str((page.frontmatter.get("source_classes") or ["unknown"])[0])
        for page in pages
    )
    by_jurisdiction = Counter(str(page.frontmatter.get("jurisdiction") or "unknown") for page in pages)
    lines.append(f"- jurisdiction_counts: {dict(sorted(by_jurisdiction.items()))}")
    lines.append(f"- source_class_counts: {dict(sorted(by_collection.items()))}")

    grouped: dict[str, list[PageEntry]] = defaultdict(list)
    for page in pages:
        source_files = page.frontmatter.get("source_files") or []
        source_key = str(source_files[0]) if source_files else page.rel
        grouped[source_key].append(page)

    for source_key, rows in list(sorted(grouped.items(), key=lambda item: item[0]))[:CLAIM_SAMPLE_LIMIT]:
        sample = rows[0]
        lines.append(
            f"- [{sample.title}](wiki/{sample.rel}) - {len(rows)} claim pages under `{source_key}` (`status: {sample.status}`)"
        )
    omitted = len(grouped) - min(len(grouped), CLAIM_SAMPLE_LIMIT)
    if omitted > 0:
        lines.append(f"- ... {omitted} more source groups omitted to keep `index.md` reviewable.")


def render(root: Path) -> str:
    ordered_types = load_taxonomy(root)
    grouped = collect_pages(root, ordered_types)
    ordered_sections = [(heading, compact) for _, heading, _, compact in ordered_types]

    lines = [
        "# Index",
        "",
        "> Auto-generated catalog entrypoint for the wiki. Read this file before drilling into individual pages.",
        "",
        "## How to use this file",
        "1. Start here.",
        "2. Identify the smallest relevant page set.",
        "3. Only then open deeper wiki pages.",
        "4. Open raw sources only when needed for verification or missing evidence.",
    ]

    for heading, compact in ordered_sections:
        lines.extend(["", f"## {heading}", ""])
        pages = grouped.get(heading, [])
        if not pages:
            lines.extend(["_None yet._", ""])
            continue

        if compact and heading == CLAIM_SECTION_NAME:
            render_claims(lines, pages)
            lines.append("")
            continue

        for entry in pages:
            suffix = f" - {entry.summary}" if entry.summary else ""
            lines.append(f"- [{entry.title}](wiki/{entry.rel}){suffix} (`status: {entry.status}`)")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def main() -> int:
    args = parse_args()
    root = Path(args.project_root).resolve()
    index_path = root / "index.md"
    index_path.write_text(render(root), encoding="utf-8")
    print(f"Wrote {index_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
