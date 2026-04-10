from __future__ import annotations

from pathlib import Path
import tomllib

from wiki_universal.utils.frontmatter import parse_frontmatter_text


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def _load_toml(path: Path) -> dict[str, object]:
    return tomllib.loads(path.read_text(encoding="utf-8"))


def test_codex_toml_files_parse() -> None:
    toml_paths = sorted((PROJECT_ROOT / ".codex").rglob("*.toml"))
    assert toml_paths

    for path in toml_paths:
        payload = _load_toml(path)
        assert payload, f"{path} should not be empty"


def test_environment_toml_documents_repo_local_commands() -> None:
    payload = _load_toml(PROJECT_ROOT / ".codex" / "environments" / "environment.toml")

    runtime = payload["runtime"]
    commands = payload["commands"]
    workflow = payload["workflow"]
    collections = payload["collections"]

    assert runtime["preferred_python"] == ".\\.venv\\Scripts\\python.exe"
    assert commands["verify"] == ".\\scripts\\wiki.ps1 verify"
    assert commands["pytest"] == ".\\.venv\\Scripts\\python.exe -m pytest -q"
    assert workflow["read_order"][0] == "AGENTS.md"
    assert set(collections) == {"xml_fmvss", "xml_kmvss", "pdf_ece"}


def test_agent_roles_define_handoff_and_overlay() -> None:
    required_terms = ["evidence", "uncertainty", "target outputs", "validation command", "Automotive regulation overlay"]

    for path in sorted((PROJECT_ROOT / ".codex" / "agents").glob("*.toml")):
        payload = _load_toml(path)
        instructions = payload["developer_instructions"]
        for term in required_terms:
            assert term in instructions, f"{path.name} is missing `{term}`"


def test_skill_files_match_names_and_cover_repo_specific_scenarios() -> None:
    expected = {
        "wiki-ingest": [
            "Representative scenario",
            "FMVSS single-source ingest",
            ".\\.venv\\Scripts\\python.exe -m wiki_universal.cli inspect-collection --collection <collection>",
            ".\\scripts\\wiki.ps1 verify",
        ],
        "wiki-query-writeback": [
            "KMVSS query writeback",
            "Facts",
            "Inference",
            "Open Questions",
        ],
        "wiki-lint": [
            "ECE lint and verify",
            ".\\scripts\\wiki.ps1 lint",
            ".\\scripts\\wiki.ps1 verify",
        ],
        "wiki-collection-onboarding": [
            "inspect-collection",
            "propose-profile",
            "apply-profile",
        ],
        "wiki-comparison-analysis": [
            "FMVSS",
            "KMVSS",
            "ECE",
            "analysis page",
        ],
        "wiki-runtime-triage": [
            "ModuleNotFoundError: fitz",
            ".\\.venv\\Scripts\\python.exe -m pytest -q",
        ],
    }

    for skill_name, snippets in expected.items():
        path = PROJECT_ROOT / ".agents" / "skills" / skill_name / "SKILL.md"
        frontmatter, body = parse_frontmatter_text(path.read_text(encoding="utf-8"))
        assert frontmatter["name"] == skill_name
        assert frontmatter["description"]
        for snippet in snippets:
            assert snippet in body, f"{skill_name} is missing `{snippet}`"
