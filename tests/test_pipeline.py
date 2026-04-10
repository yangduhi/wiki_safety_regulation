from __future__ import annotations

from pathlib import Path

from wiki_universal.ingest.service import ingest_wiki
from wiki_universal.normalize.service import normalize_collection
from wiki_universal.parse.service import parse_collection
from wiki_universal.query.service import query_writeback


def test_xml_fmvss_pipeline_materializes_source_and_claim_pages(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "raw" / "collections" / "xml_fmvss").mkdir(parents=True)
    (project_root / "configs" / "collections" / "xml_fmvss").mkdir(parents=True)
    (project_root / "configs" / "wiki").mkdir(parents=True)
    (project_root / "artifacts" / "parsed" / "runs").mkdir(parents=True)
    (project_root / "artifacts" / "normalized" / "runs").mkdir(parents=True)
    (project_root / "artifacts" / "reports" / "runs").mkdir(parents=True)
    (project_root / "wiki" / "sources").mkdir(parents=True)
    (project_root / "wiki" / "claims").mkdir(parents=True)
    (project_root / "wiki" / "entities").mkdir(parents=True)
    (project_root / "wiki" / "concepts").mkdir(parents=True)
    (project_root / "wiki" / "analyses").mkdir(parents=True)
    (project_root / "docs" / "operations" / "notes").mkdir(parents=True)
    (project_root / "docs" / "operations" / "archive").mkdir(parents=True)
    (project_root / "index.md").write_text("# Index\n", encoding="utf-8")
    (project_root / "log.md").write_text("# Log\n", encoding="utf-8")
    (project_root / "docs" / "operations" / "INDEX.md").write_text("# Operations Index\n", encoding="utf-8")
    (project_root / "docs" / "operations" / "LOG.md").write_text("# Operations Log\n", encoding="utf-8")
    (project_root / "configs" / "wiki" / "taxonomy.yaml").write_text(
        """types:
  source-summary:
    dir: sources
    index_section: Sources
    required_headings: ["## Snapshot", "## Source Details", "## Key Points", "## Evidence", "## Related Pages"]
  concept:
    dir: concepts
    index_section: Concepts
    required_headings: ["## Definition", "## Why It Matters", "## Evidence", "## Related Pages"]
  entity:
    dir: entities
    index_section: Entities
    required_headings: ["## Snapshot", "## Attributes", "## Evidence", "## Related Pages"]
  claim:
    dir: claims
    index_section: Claims
    compact: true
    required_headings: ["## Statement", "## Clause Metadata", "## Basis", "## Evidence", "## Related Claims", "## Related Pages"]
  analysis:
    dir: analyses
    index_section: Analyses
    required_headings: ["## Question", "## Answer", "## Evidence", "## Counterarguments or Alternatives"]
""",
        encoding="utf-8",
    )

    (project_root / "configs" / "collections" / "xml_fmvss" / "profile.yaml").write_text(
        """collection_id: xml_fmvss
collection_kind: regulatory-xml-section
input_root: raw/collections/xml_fmvss
parser_mode: xml_fmvss_section
language: en
source_unit: file
claim_split_rules: {}
title_rules: {source: xml_head}
evidence_rules: {store_xml_segments: true}
materialization_policy: {claims: all}
review_defaults:
  source_summary: false
  claim: false
jurisdiction: FMVSS
source_classes: [xml_fmvss]
""",
        encoding="utf-8",
    )
    (project_root / "raw" / "collections" / "xml_fmvss" / "571.101.xml").write_text(
        '<?xml version="1.0"?><DIV8><HEAD>571.101 Controls and displays</HEAD><P>S1. Scope.</P><P>S2. Purpose.</P></DIV8>',
        encoding="utf-8",
    )

    parse_payload = parse_collection(project_root=project_root, collection="xml_fmvss", run_id="run-1")
    normalize_payload = normalize_collection(project_root=project_root, collection="xml_fmvss", run_id="run-1")
    ingest_payload = ingest_wiki(project_root=project_root, collection="xml_fmvss", run_id="run-1")

    assert parse_payload["document_count"] == 1
    assert parse_payload["claim_count"] >= 2
    assert normalize_payload["claim_count"] >= 2
    assert ingest_payload["pages_written"] >= 3

    source_pages = list((project_root / "wiki" / "sources").glob("*.md"))
    claim_pages = list((project_root / "wiki" / "claims").glob("*.md"))
    assert source_pages
    assert claim_pages


def test_query_writeback_persists_analysis_page(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "wiki" / "analyses").mkdir(parents=True)
    (project_root / "artifacts" / "reports" / "runs").mkdir(parents=True)
    (project_root / "configs" / "wiki").mkdir(parents=True)
    (project_root / "docs" / "operations" / "notes").mkdir(parents=True)
    (project_root / "docs" / "operations" / "archive").mkdir(parents=True)
    (project_root / "index.md").write_text("# Index\n", encoding="utf-8")
    (project_root / "log.md").write_text("# Log\n", encoding="utf-8")
    (project_root / "docs" / "operations" / "INDEX.md").write_text("# Operations Index\n", encoding="utf-8")
    (project_root / "docs" / "operations" / "LOG.md").write_text("# Operations Log\n", encoding="utf-8")
    (project_root / "configs" / "wiki" / "taxonomy.yaml").write_text(
        """types:
  source-summary:
    dir: sources
    index_section: Sources
    required_headings: ["## Snapshot", "## Source Details", "## Key Points", "## Evidence", "## Related Pages"]
  concept:
    dir: concepts
    index_section: Concepts
    required_headings: ["## Definition", "## Why It Matters", "## Evidence", "## Related Pages"]
  entity:
    dir: entities
    index_section: Entities
    required_headings: ["## Snapshot", "## Attributes", "## Evidence", "## Related Pages"]
  claim:
    dir: claims
    index_section: Claims
    compact: true
    required_headings: ["## Statement", "## Clause Metadata", "## Basis", "## Evidence", "## Related Claims", "## Related Pages"]
  analysis:
    dir: analyses
    index_section: Analyses
    required_headings: ["## Question", "## Answer", "## Evidence", "## Counterarguments or Alternatives"]
""",
        encoding="utf-8",
    )

    (project_root / "wiki" / "analyses" / "existing.md").write_text(
        """---
record_layer: knowledge
id: existing
type: analysis
title: Existing Analysis
summary: Existing summary.
status: draft
created: 2026-04-10
updated: 2026-04-10
domains:
  - regulatory
tags:
  - analysis
confidence: medium
review_required: true
source_files: []
source_hashes: {}
source_classes:
  - analysis
last_verified_run: run-1
---
# Existing Analysis

## Question
Q

## Answer
Existing answer about FMVSS.

## Evidence
- evidence

## Counterarguments or Alternatives
- caveat
""",
        encoding="utf-8",
    )

    payload = query_writeback(
        project_root=project_root,
        question="Existing Analysis",
        writeback=True,
        run_id="run-2",
    )

    assert payload["analysis_written"] is True
    assert payload["analysis_path"] is not None
    assert Path(payload["analysis_path"]).exists()
