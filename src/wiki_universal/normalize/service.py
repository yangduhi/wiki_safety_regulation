from __future__ import annotations

from pathlib import Path
from typing import Any

from wiki_universal.parse.service import parse_collection
from wiki_universal.profiles import load_collection_profile
from wiki_universal.settings import load_project_settings
from wiki_universal.utils.files import ensure_dir, read_json, read_jsonl, write_json, write_jsonl
from wiki_universal.utils.ids import build_run_id
from wiki_universal.utils.text import slugify


def normalize_collection(
    *,
    collection: str,
    project_root: str | Path | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    settings = load_project_settings(project_root)
    active_run_id = run_id or build_run_id("normalize", collection)
    parse_root = settings.paths.parsed_root / "runs" / active_run_id
    if not parse_root.exists():
        parse_collection(collection=collection, project_root=settings.paths.project_root, run_id=active_run_id)

    profile = load_collection_profile(collection, project_root=settings.paths.project_root)
    documents = read_jsonl(parse_root / "documents.jsonl")
    claims_raw = read_jsonl(parse_root / "claims_raw.jsonl")
    parse_report = read_json(parse_root / "parse_report.json")

    run_root = ensure_dir(settings.paths.normalized_root / "runs" / active_run_id)
    normalized_documents = [_normalize_document(row, profile=profile, run_id=active_run_id) for row in documents]
    normalized_claims = [_normalize_claim(row, profile=profile, run_id=active_run_id) for row in claims_raw]

    concept_rows: list[dict[str, Any]] = []
    entity_rows = _seed_entities(collection=collection, profile=profile, run_id=active_run_id)
    relation_rows = _build_relations(normalized_documents, normalized_claims, entity_rows)

    documents_path = write_jsonl(run_root / "documents.jsonl", normalized_documents)
    claims_path = write_jsonl(run_root / "claims.jsonl", normalized_claims)
    concepts_path = write_jsonl(run_root / "concepts.jsonl", concept_rows)
    entities_path = write_jsonl(run_root / "entities.jsonl", entity_rows)
    relations_path = write_jsonl(run_root / "relations.jsonl", relation_rows)
    report = {
        "run_id": active_run_id,
        "collection_id": collection,
        "document_count": len(normalized_documents),
        "claim_count": len(normalized_claims),
        "malformed_files": parse_report.get("malformed_files", []),
        "documents_path": str(documents_path),
        "claims_path": str(claims_path),
        "concepts_path": str(concepts_path),
        "entities_path": str(entities_path),
        "relations_path": str(relations_path),
    }
    report_path = write_json(run_root / "normalize_report.json", report)
    return report | {"report_path": str(report_path)}


def _normalize_document(row: dict[str, Any], *, profile: dict[str, Any], run_id: str) -> dict[str, Any]:
    title = str(row["title"])
    language = str(row["source_language"])
    summary = (
        f"{title}에 대한 {row['jurisdiction']} 규제 문서 요약."
        if language == "ko"
        else f"{row['jurisdiction']} regulatory source summary for {title}."
    )
    return {
        "record_layer": "knowledge",
        "id": row["document_id"],
        "type": "source-summary",
        "title": title,
        "summary": summary,
        "status": "draft",
        "created": "2026-04-10",
        "updated": "2026-04-10",
        "domains": ["regulatory", str(row["jurisdiction"]).lower()],
        "tags": ["source-summary", str(row["collection_id"])],
        "confidence": "medium",
        "review_required": bool(row["review_required"]),
        "aliases": [],
        "source_files": [row["source_file"]],
        "source_hashes": {row["source_file"]: row["source_hash"]},
        "derived_from": [],
        "source_classes": list(profile.get("source_classes") or [row["collection_id"]]),
        "last_verified_run": run_id,
        "jurisdiction": row["jurisdiction"],
        "source_language": row["source_language"],
        "collection_id": row["collection_id"],
        "document_id": row["document_id"],
        "page_count": row.get("page_count"),
    }


def _normalize_claim(row: dict[str, Any], *, profile: dict[str, Any], run_id: str) -> dict[str, Any]:
    title = f"{row['document_id']} {row['clause_path']}"
    summary = (
        f"{row['jurisdiction']} 규정의 조항 `{row['clause_path']}`."
        if row["source_language"] == "ko"
        else f"Clause `{row['clause_path']}` from {row['jurisdiction']} regulation."
    )
    return {
        "record_layer": "knowledge",
        "id": row["claim_id"],
        "type": "claim",
        "title": title,
        "summary": summary,
        "status": "draft",
        "created": "2026-04-10",
        "updated": "2026-04-10",
        "domains": ["regulatory", str(row["jurisdiction"]).lower()],
        "tags": ["claim", str(row["collection_id"])],
        "confidence": "medium",
        "review_required": bool(row["review_required"]),
        "aliases": [],
        "source_files": [row["source_file"]],
        "source_hashes": {row["source_file"]: row["source_hash"]},
        "derived_from": [row["document_id"]],
        "source_classes": list(profile.get("source_classes") or [row["collection_id"]]),
        "last_verified_run": run_id,
        "claim_status": "active",
        "normative_strength": "normative",
        "jurisdiction": row["jurisdiction"],
        "source_language": row["source_language"],
        "clause_path": row["clause_path"],
        "same_as": [],
        "related_claims": [],
        "statement": row["statement"],
        "basis": row["basis"],
        "page_start": row["page_start"],
        "page_end": row["page_end"],
        "document_id": row["document_id"],
        "collection_id": row["collection_id"],
    }


def _seed_entities(*, collection: str, profile: dict[str, Any], run_id: str) -> list[dict[str, Any]]:
    jurisdiction = str(profile["jurisdiction"])
    entity_id = f"entity-{slugify(jurisdiction)}"
    return [
        {
            "record_layer": "knowledge",
            "id": entity_id,
            "type": "entity",
            "title": jurisdiction,
            "summary": f"{jurisdiction} 규제 체계 엔티티.",
            "status": "draft",
            "created": "2026-04-10",
            "updated": "2026-04-10",
            "domains": ["regulatory", jurisdiction.lower()],
            "tags": ["entity", collection],
            "confidence": "medium",
            "review_required": False,
            "aliases": [],
            "source_files": [],
            "source_hashes": {},
            "derived_from": [],
            "source_classes": list(profile.get("source_classes") or [collection]),
            "last_verified_run": run_id,
            "entity_kind": "jurisdiction",
        }
    ]


def _build_relations(documents: list[dict[str, Any]], claims: list[dict[str, Any]], entities: list[dict[str, Any]]) -> list[dict[str, Any]]:
    relations: list[dict[str, Any]] = []
    if entities:
        entity_id = entities[0]["id"]
        for document in documents:
            relations.append({"source_id": document["id"], "target_id": entity_id, "relation_type": "document_in_jurisdiction"})
        for claim in claims:
            relations.append({"source_id": claim["id"], "target_id": claim["document_id"], "relation_type": "claim_from_document"})
    return relations
