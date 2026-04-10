from __future__ import annotations

import hashlib
import subprocess
import sys
from pathlib import Path


def test_harness_scripts_pass_on_valid_fixture(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "configs" / "wiki").mkdir(parents=True)
    (project_root / "wiki" / "sources").mkdir(parents=True)
    (project_root / "wiki" / "_templates").mkdir(parents=True)
    (project_root / "docs" / "operations" / "notes").mkdir(parents=True)
    (project_root / "docs" / "operations" / "archive").mkdir(parents=True)
    (project_root / "raw" / "collections" / "demo").mkdir(parents=True)
    (project_root / "index.md").write_text("# Index\n", encoding="utf-8")
    (project_root / "log.md").write_text("# Log\n", encoding="utf-8")
    (project_root / "docs" / "operations" / "LOG.md").write_text("# Operations Log\n", encoding="utf-8")

    taxonomy = """types:
  source-summary:
    dir: sources
    index_section: Sources
    required_headings:
      - "## Snapshot"
      - "## Source Details"
      - "## Key Points"
      - "## Evidence"
      - "## Related Pages"
  concept:
    dir: concepts
    index_section: Concepts
    required_headings:
      - "## Definition"
      - "## Why It Matters"
      - "## Evidence"
      - "## Related Pages"
  entity:
    dir: entities
    index_section: Entities
    required_headings:
      - "## Snapshot"
      - "## Attributes"
      - "## Evidence"
      - "## Related Pages"
  claim:
    dir: claims
    index_section: Claims
    required_headings:
      - "## Statement"
      - "## Basis"
      - "## Evidence"
      - "## Related Pages"
  analysis:
    dir: analyses
    index_section: Analyses
    required_headings:
      - "## Question"
      - "## Answer"
      - "## Evidence"
      - "## Counterarguments or Alternatives"
"""
    (project_root / "configs" / "wiki" / "taxonomy.yaml").write_text(taxonomy, encoding="utf-8")

    raw_path = project_root / "raw" / "collections" / "demo" / "sample.txt"
    raw_path.write_text("sample source\n", encoding="utf-8")
    raw_hash = hashlib.sha256(raw_path.read_bytes()).hexdigest()

    page = f"""---
record_layer: knowledge
id: demo-source
type: source-summary
title: Demo Source
summary: A valid source summary fixture.
status: draft
created: 2026-04-10
updated: 2026-04-10
domains:
  - demo
tags:
  - demo
confidence: medium
review_required: true
source_files:
  - raw/collections/demo/sample.txt
source_hashes:
  raw/collections/demo/sample.txt: "{raw_hash}"
---
# Demo Source

## Snapshot
- kind: source

## Source Details
- collection: demo

## Key Points
- This is a fixture page.

## Evidence
- source file exists and hash is tracked.

## Related Pages
- None yet.
"""
    (project_root / "wiki" / "sources" / "demo-source.md").write_text(page, encoding="utf-8")

    scripts_root = Path(__file__).resolve().parents[1] / "harness" / "scripts"
    script_names = [
        "check_frontmatter.py",
        "check_wikilinks.py",
        "check_provenance.py",
        "check_layer_boundaries.py",
        "build_index.py",
        "build_operations_index.py",
    ]

    for script_name in script_names:
        completed = subprocess.run(
            [sys.executable, str(scripts_root / script_name), "--project-root", str(project_root)],
            capture_output=True,
            text=True,
            check=False,
        )
        assert completed.returncode == 0, completed.stdout + "\n" + completed.stderr

    index_text = (project_root / "index.md").read_text(encoding="utf-8")
    assert "Demo Source" in index_text
    operations_index_text = (project_root / "docs" / "operations" / "INDEX.md").read_text(encoding="utf-8")
    assert "Operations Index" in operations_index_text
