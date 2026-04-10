from __future__ import annotations

from datetime import UTC, datetime
import hashlib
from pathlib import Path
import re
from typing import Any
import xml.etree.ElementTree as ET

import fitz

from wiki_universal.profiles import load_collection_profile
from wiki_universal.settings import load_project_settings
from wiki_universal.utils.files import ensure_dir, write_json, write_jsonl
from wiki_universal.utils.ids import build_run_id
from wiki_universal.utils.text import normalize_whitespace, slugify


def parse_collection(
    *,
    collection: str,
    project_root: str | Path | None = None,
    run_id: str | None = None,
) -> dict[str, Any]:
    settings = load_project_settings(project_root)
    profile = load_collection_profile(collection, project_root=settings.paths.project_root)
    active_run_id = run_id or build_run_id("parse", collection)
    run_root = ensure_dir(settings.paths.parsed_root / "runs" / active_run_id)
    collection_root = settings.paths.collections_root / collection
    files = [path for path in sorted(collection_root.rglob("*")) if path.is_file() and path.name != ".gitkeep"]

    documents: list[dict[str, Any]] = []
    claims: list[dict[str, Any]] = []
    malformed_files: list[dict[str, str]] = []
    appendix_candidates: list[dict[str, Any]] = []

    for path in files:
        try:
            parsed = _parse_file(
                path=path,
                collection=collection,
                profile=profile,
                project_root=settings.paths.project_root,
            )
        except Exception as exc:
            malformed_files.append(
                {
                    "path": _relpath(path, settings.paths.project_root),
                    "error": str(exc),
                }
            )
            continue
        documents.append(parsed["document"])
        claims.extend(parsed["claims"])
        appendix_candidates.extend(parsed.get("appendix_candidates", []))

    documents_path = write_jsonl(run_root / "documents.jsonl", documents)
    claims_path = write_jsonl(run_root / "claims_raw.jsonl", claims)
    appendix_path = write_jsonl(run_root / "appendix_candidates.jsonl", appendix_candidates)
    report = {
        "run_id": active_run_id,
        "collection_id": collection,
        "parser_mode": profile["parser_mode"],
        "document_count": len(documents),
        "claim_count": len(claims),
        "malformed_files": malformed_files,
        "documents_path": str(documents_path),
        "claims_path": str(claims_path),
        "appendix_candidates_path": str(appendix_path),
        "parsed_at": datetime.now(UTC).replace(microsecond=0).isoformat(),
    }
    report_path = write_json(run_root / "parse_report.json", report)
    return report | {"report_path": str(report_path)}


def _parse_file(*, path: Path, collection: str, profile: dict[str, Any], project_root: Path) -> dict[str, Any]:
    parser_mode = str(profile["parser_mode"])
    if parser_mode == "xml_fmvss_section":
        return _parse_xml_fmvss(path=path, collection=collection, profile=profile, project_root=project_root)
    if parser_mode == "xml_kmvss_record":
        return _parse_xml_kmvss(path=path, collection=collection, profile=profile, project_root=project_root)
    if parser_mode == "pdf_text_first":
        return _parse_pdf_text_first(path=path, collection=collection, profile=profile, project_root=project_root)
    raise ValueError(f"Unsupported parser mode: {parser_mode}")


def _parse_xml_fmvss(*, path: Path, collection: str, profile: dict[str, Any], project_root: Path) -> dict[str, Any]:
    root = ET.parse(path).getroot()
    title = normalize_whitespace(_text_or_default(root.findtext("HEAD"), path.stem))
    doc_id = _document_id(collection=collection, stem=path.stem)
    source_hash = _sha256_file(path)
    source_relpath = _relpath(path, project_root)
    segments: list[dict[str, Any]] = []
    for child in root:
        text = normalize_whitespace(" ".join(part.strip() for part in child.itertext() if part and part.strip()))
        if text:
            segments.append({"tag": child.tag, "text": text})
    claims = _claims_from_segments(
        segments=segments,
        collection=collection,
        document_id=doc_id,
        title=title,
        source_file=source_relpath,
        source_hash=source_hash,
        source_language=str(profile["language"]),
        jurisdiction=str(profile["jurisdiction"]),
        review_required=bool(profile["review_defaults"]["claim"]),
    )
    document = _document_record(
        collection=collection,
        document_id=doc_id,
        title=title,
        source_file=source_relpath,
        source_hash=source_hash,
        source_language=str(profile["language"]),
        jurisdiction=str(profile["jurisdiction"]),
        parser_mode=str(profile["parser_mode"]),
        review_required=bool(profile["review_defaults"]["source_summary"]),
    )
    return {"document": document, "claims": claims, "appendix_candidates": []}


def _parse_xml_kmvss(*, path: Path, collection: str, profile: dict[str, Any], project_root: Path) -> dict[str, Any]:
    root = ET.parse(path).getroot()
    sectno = normalize_whitespace(root.findtext("SECTNO") or path.stem)
    subject = normalize_whitespace(root.findtext("SUBJECT") or path.stem)
    content = root.findtext("CONTENT") or ""
    title = normalize_whitespace(f"{sectno} {subject}")
    doc_id = _document_id(collection=collection, stem=path.stem)
    source_hash = _sha256_file(path)
    source_relpath = _relpath(path, project_root)
    segments = [
        {"tag": "CONTENT", "text": normalize_whitespace(line)}
        for line in content.splitlines()
        if normalize_whitespace(line)
    ]
    claims = _claims_from_segments(
        segments=segments,
        collection=collection,
        document_id=doc_id,
        title=title,
        source_file=source_relpath,
        source_hash=source_hash,
        source_language=str(profile["language"]),
        jurisdiction=str(profile["jurisdiction"]),
        review_required=bool(profile["review_defaults"]["claim"]),
    )
    document = _document_record(
        collection=collection,
        document_id=doc_id,
        title=title,
        source_file=source_relpath,
        source_hash=source_hash,
        source_language=str(profile["language"]),
        jurisdiction=str(profile["jurisdiction"]),
        parser_mode=str(profile["parser_mode"]),
        review_required=bool(profile["review_defaults"]["source_summary"]),
    )
    return {"document": document, "claims": claims, "appendix_candidates": []}


def _parse_pdf_text_first(*, path: Path, collection: str, profile: dict[str, Any], project_root: Path) -> dict[str, Any]:
    doc = fitz.open(path)
    try:
        source_hash = _sha256_file(path)
        source_relpath = _relpath(path, project_root)
        first_page_lines: list[str] = []
        all_segments: list[dict[str, Any]] = []
        appendix_candidates: list[dict[str, Any]] = []
        for page_index in range(doc.page_count):
            page = doc[page_index]
            lines = [normalize_whitespace(line) for line in page.get_text("text").splitlines() if normalize_whitespace(line)]
            if page_index == 0:
                first_page_lines = lines[:20]
            for line in lines:
                all_segments.append({"tag": "LINE", "text": line, "page_no": page_index + 1})
                if line.lower().startswith(("annex", "appendix")):
                    appendix_candidates.append(
                        {
                            "page_no": page_index + 1,
                            "heading": line,
                            "source_file": source_relpath,
                        }
                    )
        title = _pdf_title(path.stem, first_page_lines)
        doc_id = _document_id(collection=collection, stem=path.stem)
        claims = _claims_from_segments(
            segments=all_segments,
            collection=collection,
            document_id=doc_id,
            title=title,
            source_file=source_relpath,
            source_hash=source_hash,
            source_language=str(profile["language"]),
            jurisdiction=str(profile["jurisdiction"]),
            review_required=bool(profile["review_defaults"]["claim"]),
        )
        document = _document_record(
            collection=collection,
            document_id=doc_id,
            title=title,
            source_file=source_relpath,
            source_hash=source_hash,
            source_language=str(profile["language"]),
            jurisdiction=str(profile["jurisdiction"]),
            parser_mode=str(profile["parser_mode"]),
            review_required=bool(profile["review_defaults"]["source_summary"]),
            page_count=doc.page_count,
        )
        return {"document": document, "claims": claims, "appendix_candidates": appendix_candidates}
    finally:
        doc.close()


def _claims_from_segments(
    *,
    segments: list[dict[str, Any]],
    collection: str,
    document_id: str,
    title: str,
    source_file: str,
    source_hash: str,
    source_language: str,
    jurisdiction: str,
    review_required: bool,
) -> list[dict[str, Any]]:
    claims: list[dict[str, Any]] = []
    current: dict[str, Any] | None = None

    for segment in segments:
        text = str(segment.get("text") or "").strip()
        if not text:
            continue
        marker = _clause_marker(text)
        if marker is not None:
            if current is not None:
                claims.append(_finalize_claim(current, title=title))
            current = {
                "marker": marker,
                "lines": [text],
                "page_start": segment.get("page_no"),
                "page_end": segment.get("page_no"),
            }
        elif current is not None:
            current["lines"].append(text)
            if segment.get("page_no"):
                current["page_end"] = segment["page_no"]

    if current is not None:
        claims.append(_finalize_claim(current, title=title))

    if not claims:
        claims = [
            {
                "clause_path": "document",
                "title_fragment": title,
                "statement": title,
                "basis": title,
                "page_start": None,
                "page_end": None,
            }
        ]

    out: list[dict[str, Any]] = []
    for claim in claims:
        claim_slug = slugify(f"{document_id}-{claim['clause_path']}")
        out.append(
            {
                "claim_id": f"claim-{claim_slug}",
                "document_id": document_id,
                "collection_id": collection,
                "title_fragment": claim["title_fragment"],
                "clause_path": claim["clause_path"],
                "statement": claim["statement"],
                "basis": claim["basis"],
                "page_start": claim["page_start"],
                "page_end": claim["page_end"],
                "source_file": source_file,
                "source_hash": source_hash,
                "source_language": source_language,
                "jurisdiction": jurisdiction,
                "review_required": review_required,
            }
        )
    return out


def _finalize_claim(current: dict[str, Any], *, title: str) -> dict[str, Any]:
    lines = [normalize_whitespace(line) for line in current["lines"] if normalize_whitespace(line)]
    statement = lines[0] if lines else title
    basis = "\n".join(lines)
    return {
        "clause_path": _normalize_marker(str(current["marker"])),
        "title_fragment": statement[:120],
        "statement": statement,
        "basis": basis,
        "page_start": current.get("page_start"),
        "page_end": current.get("page_end"),
    }


def _clause_marker(text: str) -> str | None:
    patterns = [
        r"^(S\d+(?:\.\d+)*)\b",
        r"^(\d+\.\d+|\d+)\b",
        r"^([가-힣])\.",
        r"^(\(\d+\))",
        r"^(\([a-z]\))",
    ]
    for pattern in patterns:
        match = re.match(pattern, text)
        if match:
            return match.group(1)
    return None


def _normalize_marker(marker: str) -> str:
    return marker.strip().replace("(", "").replace(")", "").replace(".", "-")


def _document_record(
    *,
    collection: str,
    document_id: str,
    title: str,
    source_file: str,
    source_hash: str,
    source_language: str,
    jurisdiction: str,
    parser_mode: str,
    review_required: bool,
    page_count: int | None = None,
) -> dict[str, Any]:
    return {
        "document_id": document_id,
        "collection_id": collection,
        "title": title,
        "source_file": source_file,
        "source_hash": source_hash,
        "source_language": source_language,
        "jurisdiction": jurisdiction,
        "parser_mode": parser_mode,
        "review_required": review_required,
        "page_count": page_count,
    }


def _document_id(*, collection: str, stem: str) -> str:
    return f"{collection}--{slugify(stem)}"


def _sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _text_or_default(value: str | None, default: str) -> str:
    return value.strip() if value and value.strip() else default


def _pdf_title(default: str, lines: list[str]) -> str:
    for line in lines:
        lowered = line.lower()
        if lowered.startswith("un regulation") or lowered.startswith("ece") or "regulation" in lowered:
            return line
    return lines[0] if lines else default


def _relpath(path: Path, project_root: Path) -> str:
    return str(path.relative_to(project_root)).replace("\\", "/")
