from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ProjectPaths:
    project_root: Path
    raw_root: Path
    collections_root: Path
    artifacts_root: Path
    reports_root: Path
    manifests_root: Path
    scan_root: Path
    parsed_root: Path
    normalized_root: Path
    docs_root: Path
    operations_root: Path
    operations_notes_root: Path
    operations_archive_root: Path
    operations_index: Path
    operations_log: Path
    wiki_root: Path
    taxonomy_config: Path
    query_config: Path
    lint_config: Path
    collection_configs_root: Path
    root_index: Path
    root_log: Path


@dataclass(frozen=True)
class ProjectSettings:
    paths: ProjectPaths


def load_project_settings(project_root: str | Path | None = None) -> ProjectSettings:
    root = Path(project_root or Path.cwd()).resolve()
    return ProjectSettings(
        paths=ProjectPaths(
            project_root=root,
            raw_root=root / "raw",
            collections_root=root / "raw" / "collections",
            artifacts_root=root / "artifacts",
            reports_root=root / "artifacts" / "reports",
            manifests_root=root / "artifacts" / "manifests",
            scan_root=root / "artifacts" / "scan",
            parsed_root=root / "artifacts" / "parsed",
            normalized_root=root / "artifacts" / "normalized",
            docs_root=root / "docs",
            operations_root=root / "docs" / "operations",
            operations_notes_root=root / "docs" / "operations" / "notes",
            operations_archive_root=root / "docs" / "operations" / "archive",
            operations_index=root / "docs" / "operations" / "INDEX.md",
            operations_log=root / "docs" / "operations" / "LOG.md",
            wiki_root=root / "wiki",
            taxonomy_config=root / "configs" / "wiki" / "taxonomy.yaml",
            query_config=root / "configs" / "wiki" / "query.yaml",
            lint_config=root / "configs" / "wiki" / "lint.yaml",
            collection_configs_root=root / "configs" / "collections",
            root_index=root / "index.md",
            root_log=root / "log.md",
        )
    )
