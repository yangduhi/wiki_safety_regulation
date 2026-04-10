from __future__ import annotations

from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from wiki_universal.settings import load_project_settings
from wiki_universal.utils.files import ensure_dir, write_json
from wiki_universal.utils.frontmatter import parse_frontmatter_file
from wiki_universal.utils.ids import build_run_id
from wiki_universal.verify.service import run_checks


def lint_reflect(
    *,
    project_root: str | Path | None = None,
    collection: str | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    settings = load_project_settings(project_root)
    active_run_id = run_id or build_run_id("lint", collection or "all")
    reports_root = ensure_dir(settings.paths.reports_root / "runs" / active_run_id)
    results = run_checks(
        check_names=["frontmatter", "links", "provenance", "boundaries"],
        project_root=settings.paths.project_root,
    )
    pages = _load_knowledge_pages(settings.paths.wiki_root, collection=collection)
    duplicate_titles = _duplicate_titles(pages)
    orphan_claims = _orphan_claims(pages)
    comparison_gap = _missing_comparison_analysis(pages)

    payload = {
        "run_id": active_run_id,
        "collection": collection,
        "status": "passed" if all(result["passed"] for result in results) else "failed",
        "checks": results,
        "duplicate_titles": duplicate_titles,
        "orphan_claims": orphan_claims,
        "comparison_gap": comparison_gap,
        "open_risks": _open_risks(duplicate_titles, orphan_claims, comparison_gap),
    }
    report_path = write_json(reports_root / "lint_reflect_report.json", payload)
    return payload | {"report_path": str(report_path)}


def _load_knowledge_pages(wiki_root: Path, *, collection: str | None) -> list[dict[str, Any]]:
    pages: list[dict[str, Any]] = []
    for path in sorted(wiki_root.rglob("*.md")):
        if "_templates" in path.parts or path.name in {"README.md", ".gitkeep"}:
            continue
        frontmatter, body = parse_frontmatter_file(path)
        if str(frontmatter.get("record_layer") or "knowledge") != "knowledge":
            continue
        if collection and str(frontmatter.get("collection_id") or "") not in {"", collection}:
            continue
        pages.append({"path": path, "frontmatter": frontmatter, "body": body})
    return pages


def _duplicate_titles(pages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, list[str]] = defaultdict(list)
    for page in pages:
        grouped[str(page["frontmatter"].get("title") or page["path"].stem)].append(str(page["path"]))
    return [{"title": title, "paths": paths} for title, paths in grouped.items() if len(paths) > 1]


def _orphan_claims(pages: list[dict[str, Any]]) -> list[str]:
    claim_refs = {
        str(page["path"].relative_to(page["path"].parents[2]).as_posix()).removeprefix("wiki/").removesuffix(".md")
        for page in pages
        if str(page["frontmatter"].get("type") or "") == "claim"
    }
    inbound = Counter()
    for page in pages:
        for ref in claim_refs:
            if f"[[{ref}]]" in page["body"]:
                inbound[ref] += 1
    return sorted(ref for ref in claim_refs if inbound[ref] == 0)


def _missing_comparison_analysis(pages: list[dict[str, Any]]) -> dict[str, Any]:
    jurisdictions = {
        str(page["frontmatter"].get("jurisdiction"))
        for page in pages
        if page["frontmatter"].get("jurisdiction")
    }
    has_analysis = any(str(page["frontmatter"].get("type") or "") == "analysis" for page in pages)
    return {
        "jurisdiction_count": len(jurisdictions),
        "analysis_present": has_analysis,
        "missing": len(jurisdictions) > 1 and not has_analysis,
    }


def _open_risks(duplicate_titles: list[dict[str, Any]], orphan_claims: list[str], comparison_gap: dict[str, Any]) -> list[str]:
    risks: list[str] = []
    if duplicate_titles:
        risks.append(f"duplicate_title_groups={len(duplicate_titles)}")
    if orphan_claims:
        risks.append(f"orphan_claims={len(orphan_claims)}")
    if comparison_gap.get("missing"):
        risks.append("comparison_analysis_missing=true")
    return risks
