---
name: wiki-ingest
description: Ingest one or more raw sources into the persistent wiki, update the minimum downstream pages, refresh `index.md`, append `log.md`, and run repository-local verification. Use for FMVSS, KMVSS, and ECE collection ingest work where durable writeback is required.
---

# Wiki ingest

## Start

- Read `AGENTS.md`, `index.md`, `docs/operations/notes/architecture.md`, and `docs/operations/notes/operating-rules.md` first.
- Read `configs/collections/<collection>/profile.yaml` before touching raw files.
- Read the smallest relevant existing page set in `wiki/` before creating anything new.

## Execute

1. Confirm every target input is under `raw/collections/<collection>/`.
2. Keep `raw/` immutable. Never edit, rename, move, normalize, or delete source files.
3. Inspect the collection first:

```powershell
.\.venv\Scripts\python.exe -m wiki_universal.cli inspect-collection --collection <collection>
```

4. Compute source hashes for any raw file used as direct evidence:

```powershell
.\.venv\Scripts\python.exe harness/scripts/hash_file.py <RAW_PATH>
```

5. Prefer updating an existing `source-summary`, `claim`, `entity`, `concept`, or `analysis` page when the title or document identity already exists.
6. Create new pages only when no stable page already covers the same source unit or concept.
7. Refresh the repository indexes and then verify:

```powershell
.\scripts\wiki.ps1 verify
```

## Provenance checklist

- Keep `source_files` and `source_hashes` accurate for every page that cites source material.
- Preserve `derived_from`, `source_classes`, `last_verified_run`, and `review_required`.
- Keep facts grounded in visible evidence and mark uncertainty explicitly.

## Collection overlays

- FMVSS: prefer XML section structure and clause-level claim materialization.
- KMVSS: expect shell display artifacts for Korean text; trust explicit UTF-8 reads over console rendering.
- ECE PDF: keep confidence conservative, flag annex or appendix candidates, and preserve elevated review flags.

## Merge rule

- Merge into an existing page when the source unit, jurisdiction entity, or concept is already represented.
- Split into a new page only when the existing page would become ambiguous, multi-source in the wrong way, or too broad to verify.

## Representative scenario

- FMVSS single-source ingest: inspect and ingest `raw/collections/xml_fmvss/571.101.xml`, materialize one `source-summary`, and keep the resulting claim pages clause-oriented rather than document-generic.

## Done

- `index.md` is current after wiki changes.
- `log.md` has exactly one append-only entry for the ingest action.
- `.\scripts\wiki.ps1 verify` passes.
- Any unresolved ambiguity is called out in the final summary.
