# Universal Wiki Engine

A file-first, Codex-operated regulatory wiki for turning source collections into durable markdown knowledge.

## What this repository is for

This repository maintains a persistent wiki over regulatory corpora.

It keeps four layers separate:

1. `raw/` for immutable source collections
2. `artifacts/` for run-scoped intermediate outputs
3. `wiki/` for live knowledge only
4. `docs/operations/` for architecture, onboarding, audits, and operational notes

## Current collections

- `pdf_ece`
- `xml_fmvss`
- `xml_kmvss`

## Quick start

### Windows

```powershell
.\scripts\bootstrap.ps1
.\scripts\wiki.ps1 verify
.\.venv\Scripts\python.exe -m wiki_universal.cli --help
```

## Repository map

- `AGENTS.md` - repository contract and schema/control layer
- `index.md` - auto-generated live knowledge entrypoint
- `log.md` - append-only live knowledge log
- `docs/operations/` - operations notes, audits, onboarding, and architecture
- `raw/collections/` - immutable source collections
- `artifacts/` - run-scoped generated outputs
- `wiki/` - live knowledge pages
- `configs/wiki/` - global wiki configuration
- `configs/collections/` - collection-specific profiles
- `harness/scripts/` - deterministic checks and index generation
- `.codex/` - project-scoped Codex defaults and subagent roles
- `.agents/skills/` - reusable wiki skills
- `src/wiki_universal/` - package source
- `tests/` - onboarding, retrieval, and boundary validation tests

## Common commands

```powershell
.\.venv\Scripts\python.exe -m wiki_universal.cli inspect-collection --collection xml_fmvss
.\.venv\Scripts\python.exe -m wiki_universal.cli propose-profile --collection xml_fmvss
.\.venv\Scripts\python.exe -m wiki_universal.cli apply-profile --collection xml_fmvss
.\.venv\Scripts\python.exe -m wiki_universal.cli run --collection xml_fmvss
.\.venv\Scripts\python.exe -m wiki_universal.cli query-writeback "FMVSS 571.101의 목적은 무엇인가?" --collection xml_fmvss --writeback
.\.venv\Scripts\python.exe -m wiki_universal.cli verify
```
