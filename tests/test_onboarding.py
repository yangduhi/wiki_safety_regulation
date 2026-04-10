from __future__ import annotations

from pathlib import Path

from wiki_universal.onboarding import inspect_collection, propose_profile


def test_inspect_collection_detects_malformed_xml(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    collection_root = project_root / "raw" / "collections" / "xml_fmvss"
    collection_root.mkdir(parents=True)
    (project_root / "artifacts" / "reports" / "runs").mkdir(parents=True)
    (project_root / "configs" / "collections" / "xml_fmvss").mkdir(parents=True)

    (project_root / "configs" / "collections" / "xml_fmvss" / "profile.yaml").write_text(
        """collection_id: xml_fmvss
parser_mode: xml_fmvss_section
language: en
jurisdiction: FMVSS
source_classes: [xml_fmvss]
review_defaults:
  source_summary: false
  claim: false
""",
        encoding="utf-8",
    )
    (collection_root / "good.xml").write_text('<?xml version="1.0"?><DIV8><HEAD>Title</HEAD><P>S1. Scope.</P></DIV8>', encoding="utf-8")
    (collection_root / "bad.xml").write_text("<DIV8", encoding="utf-8")

    payload = inspect_collection(project_root=project_root, collection="xml_fmvss")

    assert payload["file_count"] == 2
    assert payload["xml_root_counts"]["DIV8"] == 1
    assert len(payload["malformed_files"]) == 1


def test_propose_profile_writes_artifacts(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    collection_root = project_root / "raw" / "collections" / "xml_kmvss"
    collection_root.mkdir(parents=True)
    (project_root / "artifacts" / "reports" / "runs").mkdir(parents=True)
    (project_root / "configs" / "collections" / "xml_kmvss").mkdir(parents=True)

    (project_root / "configs" / "collections" / "xml_kmvss" / "profile.yaml").write_text(
        """collection_id: xml_kmvss
parser_mode: xml_kmvss_record
language: ko
jurisdiction: KMVSS
source_classes: [xml_kmvss]
review_defaults:
  source_summary: false
  claim: false
""",
        encoding="utf-8",
    )
    (collection_root / "one.xml").write_text(
        '<?xml version="1.0"?><KMVSS><SECTNO>별표 1</SECTNO><SUBJECT>제목</SUBJECT><CONTENT>1. 조항</CONTENT></KMVSS>',
        encoding="utf-8",
    )

    payload = propose_profile(project_root=project_root, collection="xml_kmvss")

    assert Path(payload["json_path"]).exists()
    assert Path(payload["markdown_path"]).exists()
    assert payload["recommended_profile"]["parser_mode"] == "xml_kmvss_record"
