from __future__ import annotations

from pathlib import Path

from wiki_universal.scan.service import scan_sources


def test_scan_sources_emits_report_and_manifest(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "raw" / "collections" / "demo").mkdir(parents=True)
    (project_root / "artifacts" / "manifests" / "runs").mkdir(parents=True)
    (project_root / "artifacts" / "scan" / "runs").mkdir(parents=True)
    (project_root / "configs" / "collections" / "demo").mkdir(parents=True)

    (project_root / "configs" / "collections" / "demo" / "profile.yaml").write_text(
        """collection_id: demo
parser_mode: xml_fmvss_section
language: en
jurisdiction: DEMO
source_classes: [demo]
review_defaults:
  source_summary: false
  claim: false
""",
        encoding="utf-8",
    )
    (project_root / "raw" / "collections" / "demo" / "note.md").write_text("# Demo\n", encoding="utf-8")

    payload = scan_sources(project_root=project_root, collection="demo")

    assert payload["file_count"] == 1
    assert Path(payload["report_path"]).exists()
    assert Path(payload["manifest_path"]).exists()
    assert payload["status"] == "scanned"


def test_scan_sources_without_collection_scans_all_sources(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "raw" / "collections" / "alpha").mkdir(parents=True)
    (project_root / "raw" / "collections" / "beta").mkdir(parents=True)
    (project_root / "artifacts" / "manifests" / "runs").mkdir(parents=True)
    (project_root / "artifacts" / "scan" / "runs").mkdir(parents=True)
    (project_root / "configs" / "collections" / "alpha").mkdir(parents=True)
    (project_root / "configs" / "collections" / "beta").mkdir(parents=True)

    (project_root / "configs" / "collections" / "alpha" / "profile.yaml").write_text(
        """collection_id: alpha
parser_mode: xml_fmvss_section
language: en
jurisdiction: ALPHA
source_classes: [alpha]
review_defaults:
  source_summary: false
  claim: false
""",
        encoding="utf-8",
    )
    (project_root / "configs" / "collections" / "beta" / "profile.yaml").write_text(
        """collection_id: beta
parser_mode: xml_fmvss_section
language: en
jurisdiction: BETA
source_classes: [beta]
review_defaults:
  source_summary: false
  claim: false
""",
        encoding="utf-8",
    )
    (project_root / "raw" / "collections" / "alpha" / "one.xml").write_text(
        '<?xml version="1.0"?><DIV8><HEAD>Alpha</HEAD></DIV8>',
        encoding="utf-8",
    )
    (project_root / "raw" / "collections" / "beta" / "two.md").write_text("# Beta\n", encoding="utf-8")

    payload = scan_sources(project_root=project_root)

    assert payload["collection_id"] is None
    assert payload["file_count"] == 2
    assert "DIV8" in payload["xml_root_counts"]
