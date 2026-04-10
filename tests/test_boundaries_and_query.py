from __future__ import annotations

from pathlib import Path
import subprocess
import sys

from wiki_universal.query.service import query_writeback
from wiki_universal.utils.files import write_text
from wiki_universal.utils.frontmatter import render_frontmatter


def test_query_excludes_operations_notes(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "wiki" / "analyses").mkdir(parents=True)
    (project_root / "docs" / "operations" / "notes").mkdir(parents=True)
    (project_root / "artifacts" / "reports" / "runs").mkdir(parents=True)

    write_text(
        project_root / "wiki" / "analyses" / "live-analysis.md",
        render_frontmatter(
            {
                "record_layer": "knowledge",
                "id": "live-analysis",
                "type": "analysis",
                "title": "FMVSS analysis",
                "summary": "Live knowledge summary.",
                "status": "draft",
                "created": "2026-04-10",
                "updated": "2026-04-10",
                "domains": ["regulatory"],
                "tags": ["analysis"],
                "confidence": "medium",
                "review_required": True,
                "source_files": [],
                "source_hashes": {},
                "source_classes": ["analysis"],
                "last_verified_run": "run-1",
            }
        )
        + "# FMVSS analysis\n\n## Question\nQ\n\n## Answer\nKnowledge answer.\n\n## Evidence\n- evidence\n\n## Counterarguments or Alternatives\n- caveat\n",
    )

    write_text(
        project_root / "docs" / "operations" / "notes" / "ops-note.md",
        render_frontmatter(
            {
                "record_layer": "operations",
                "id": "ops-note",
                "title": "FMVSS analysis",
                "summary": "Operations-only note.",
                "status": "active",
                "created": "2026-04-10",
                "updated": "2026-04-10",
                "tags": ["operations"],
            }
        )
        + "# Ops note\n",
    )

    payload = query_writeback(project_root=project_root, question="FMVSS analysis", writeback=False)

    assert payload["matched_pages"] == ["analyses/live-analysis"]


def test_layer_boundary_check_detects_operations_page_in_wiki(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "wiki" / "analyses").mkdir(parents=True)
    (project_root / "docs" / "operations").mkdir(parents=True)
    (project_root / "index.md").write_text("# Index\n", encoding="utf-8")
    (project_root / "log.md").write_text("# Log\n", encoding="utf-8")

    write_text(
        project_root / "wiki" / "analyses" / "bad.md",
        render_frontmatter(
            {
                "record_layer": "operations",
                "id": "bad",
                "type": "analysis",
                "title": "Bad page",
                "summary": "Should not be here.",
                "status": "draft",
                "created": "2026-04-10",
                "updated": "2026-04-10",
                "domains": ["regulatory"],
                "tags": ["analysis"],
                "confidence": "medium",
                "review_required": True,
                "source_files": [],
                "source_hashes": {},
                "source_classes": ["analysis"],
                "last_verified_run": "run-1",
            }
        )
        + "# Bad page\n\n## Question\nQ\n\n## Answer\nA\n\n## Evidence\n- e\n\n## Counterarguments or Alternatives\n- c\n",
    )

    script = Path(__file__).resolve().parents[1] / "harness" / "scripts" / "check_layer_boundaries.py"
    completed = subprocess.run(
        [sys.executable, str(script), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode != 0


def test_layer_boundary_check_detects_operations_path_leakage_in_root_files(tmp_path: Path) -> None:
    project_root = tmp_path / "project"
    (project_root / "wiki").mkdir(parents=True)
    (project_root / "docs" / "operations" / "notes").mkdir(parents=True)
    (project_root / "index.md").write_text("# Index\n- docs/operations/notes/x.md\n", encoding="utf-8")
    (project_root / "log.md").write_text("# Log\n- docs/operations/notes/x.md\n", encoding="utf-8")
    script = Path(__file__).resolve().parents[1] / "harness" / "scripts" / "check_layer_boundaries.py"
    completed = subprocess.run(
        [sys.executable, str(script), "--project-root", str(project_root)],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode != 0
