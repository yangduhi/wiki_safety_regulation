from __future__ import annotations

from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from wiki_universal.normalize.service import normalize_collection
from wiki_universal.operations import append_knowledge_log, rebuild_indexes
from wiki_universal.settings import load_project_settings
from wiki_universal.utils.files import read_jsonl, write_text
from wiki_universal.utils.frontmatter import render_frontmatter
from wiki_universal.utils.text import slugify


def ingest_wiki(
    *,
    project_root: str | Path | None = None,
    collection: str | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    if not collection:
        raise ValueError("ingest requires --collection")
    settings = load_project_settings(project_root)
    active_run_id = run_id
    normalize_report = normalize_collection(collection=collection, project_root=settings.paths.project_root, run_id=active_run_id)
    active_run_id = str(normalize_report["run_id"])
    run_root = settings.paths.normalized_root / "runs" / active_run_id

    documents = read_jsonl(run_root / "documents.jsonl")
    claims = read_jsonl(run_root / "claims.jsonl")
    entities = read_jsonl(run_root / "entities.jsonl")
    concepts = read_jsonl(run_root / "concepts.jsonl")

    doc_to_claims: dict[str, list[dict[str, Any]]] = {}
    for claim in claims:
        doc_to_claims.setdefault(str(claim["document_id"]), []).append(claim)

    written_files: list[str] = []
    for document in documents:
        path = settings.paths.wiki_root / "sources" / f"{slugify(str(document['id']))}.md"
        write_text(path, _render_source_summary(document, doc_to_claims.get(str(document["document_id"]), [])))
        written_files.append(path.relative_to(settings.paths.project_root).as_posix())

    for claim in claims:
        path = settings.paths.wiki_root / "claims" / f"{slugify(str(claim['id']))}.md"
        write_text(path, _render_claim_page(claim))
        written_files.append(path.relative_to(settings.paths.project_root).as_posix())

    for entity in entities:
        path = settings.paths.wiki_root / "entities" / f"{slugify(str(entity['id']))}.md"
        write_text(path, _render_entity_page(entity))
        written_files.append(path.relative_to(settings.paths.project_root).as_posix())

    for concept in concepts:
        path = settings.paths.wiki_root / "concepts" / f"{slugify(str(concept['id']))}.md"
        write_text(path, _render_concept_page(concept))
        written_files.append(path.relative_to(settings.paths.project_root).as_posix())

    append_knowledge_log(
        title=f"Ingested collection {collection}",
        details=[
            f"- run_id: `{active_run_id}`",
            f"- collection_id: `{collection}`",
            f"- source_pages_written: {len(documents)}",
            f"- claim_pages_written: {len(claims)}",
            f"- entity_pages_written: {len(entities)}",
            f"- concept_pages_written: {len(concepts)}",
        ],
        project_root=settings.paths.project_root,
        operation="ingest",
    )
    rebuild_indexes(project_root=settings.paths.project_root, include_operations=True)

    return {
        "run_id": active_run_id,
        "collection": collection,
        "status": "ingested",
        "pages_written": len(written_files),
        "written_files": written_files,
    }


def write_analysis_page(
    *,
    question: str,
    answer: str,
    matched_pages: list[str],
    source_files: list[str],
    source_hashes: dict[str, str],
    run_id: str,
    project_root: str | Path | None = None,
) -> Path:
    settings = load_project_settings(project_root)
    title_slug = slugify(question)[:100]
    path = settings.paths.wiki_root / "analyses" / f"{title_slug}.md"
    frontmatter = {
        "record_layer": "knowledge",
        "id": f"analysis-{title_slug}",
        "type": "analysis",
        "title": question,
        "summary": answer[:140] if answer else question,
        "status": "draft",
        "created": _today(),
        "updated": _today(),
        "domains": ["regulatory"],
        "tags": ["analysis"],
        "confidence": "medium",
        "review_required": True,
        "aliases": [],
        "source_files": source_files,
        "source_hashes": source_hashes,
        "derived_from": matched_pages,
        "source_classes": ["analysis"],
        "last_verified_run": run_id,
    }
    body = [
        render_frontmatter(frontmatter),
        f"# {question}",
        "",
        "## Question",
        question,
        "",
        "## Answer",
        answer,
        "",
        "## Evidence",
    ]
    if matched_pages:
        body.extend(f"- supporting_page: [[{page}]]" for page in matched_pages)
    else:
        body.append("- No matched knowledge pages were available.")
    body.extend(["", "## Counterarguments or Alternatives", "- This analysis should be reviewed before being treated as settled.", ""])
    write_text(path, "\n".join(body))
    append_knowledge_log(
        title=question,
        details=[
            f"- run_id: `{run_id}`",
            f"- analysis_path: `{path.relative_to(settings.paths.project_root).as_posix()}`",
        ],
        project_root=settings.paths.project_root,
        operation="query-writeback",
    )
    rebuild_indexes(project_root=settings.paths.project_root, include_operations=True)
    return path


def _render_source_summary(document: dict[str, Any], claims: list[dict[str, Any]]) -> str:
    frontmatter = dict(document)
    title = str(document["title"])
    lines = [
        render_frontmatter(frontmatter),
        f"# {title}",
        "",
        "## Snapshot",
        f"- jurisdiction: {document['jurisdiction']}",
        f"- source_language: {document['source_language']}",
        f"- collection_id: {document['collection_id']}",
        "",
        "## Source Details",
        f"- document_id: {document['document_id']}",
        f"- source_file: {document['source_files'][0] if document.get('source_files') else 'n/a'}",
        f"- page_count: {document.get('page_count') or 'n/a'}",
        "",
        "## Key Points",
        f"- {document['summary']}",
        f"- claim_count: {len(claims)}",
        "",
        "## Evidence",
    ]
    for source_file in document.get("source_files") or []:
        lines.append(
            f"- source_file: {source_file} | source_hash: {document['source_hashes'].get(source_file, 'missing')}"
        )
    lines.extend(["", "## Related Pages"])
    for claim in claims[:30]:
        lines.append(f"- [[claims/{slugify(str(claim['id']))}]]")
    if len(claims) > 30:
        lines.append(f"- ... {len(claims) - 30} more claim pages omitted.")
    lines.append("")
    return "\n".join(lines)


def _render_claim_page(claim: dict[str, Any]) -> str:
    frontmatter = dict(claim)
    lines = [
        render_frontmatter(frontmatter),
        f"# {claim['title']}",
        "",
        "## Statement",
        claim["statement"],
        "",
        "## Clause Metadata",
        f"- jurisdiction: {claim['jurisdiction']}",
        f"- source_language: {claim['source_language']}",
        f"- clause_path: {claim['clause_path']}",
        f"- claim_status: {claim['claim_status']}",
        f"- normative_strength: {claim['normative_strength']}",
        "",
        "## Basis",
        claim["basis"],
        "",
        "## Evidence",
        f"- source_file: {claim['source_files'][0] if claim.get('source_files') else 'n/a'} | source_hash: {next(iter(claim['source_hashes'].values()), 'missing')}",
        "",
        "## Related Claims",
    ]
    for related in claim.get("related_claims") or []:
        lines.append(f"- [[claims/{slugify(str(related))}]]")
    if not (claim.get("related_claims") or []):
        lines.append("- None yet.")
    lines.extend(
        [
            "",
            "## Related Pages",
            f"- [[sources/{slugify(str(claim['document_id']))}]]",
            f"- [[entities/{slugify('entity-' + str(claim['jurisdiction']).lower())}]]",
            "",
        ]
    )
    return "\n".join(lines)


def _render_entity_page(entity: dict[str, Any]) -> str:
    lines = [
        render_frontmatter(entity),
        f"# {entity['title']}",
        "",
        "## Snapshot",
        f"- entity_kind: {entity.get('entity_kind', 'unknown')}",
        "",
        "## Attributes",
        f"- domain: {', '.join(entity.get('domains') or [])}",
        "",
        "## Evidence",
        "- Derived from active collection profiles and normalized corpus metadata.",
        "",
        "## Related Pages",
        "- None yet.",
        "",
    ]
    return "\n".join(lines)


def _render_concept_page(concept: dict[str, Any]) -> str:
    lines = [
        render_frontmatter(concept),
        f"# {concept['title']}",
        "",
        "## Definition",
        concept.get("definition", concept["summary"]),
        "",
        "## Why It Matters",
        concept["summary"],
        "",
        "## Evidence",
        "- Derived from normalized corpus patterns.",
        "",
        "## Related Pages",
        "- None yet.",
        "",
    ]
    return "\n".join(lines)


def _today() -> str:
    return datetime.now(UTC).strftime("%Y-%m-%d")
