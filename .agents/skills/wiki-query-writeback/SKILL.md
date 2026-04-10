---
name: wiki-query-writeback
description: Answer a non-trivial question from the persistent wiki and preserve the reusable result as an analysis page or targeted page update. Use when a regulatory or comparative question over FMVSS, KMVSS, or ECE should become durable knowledge rather than stay only in chat.
---

# Wiki query + writeback

## Grounding order

1. Read `AGENTS.md` and `index.md`.
2. Read the minimum relevant pages in `wiki/`.
3. Read raw files only when the wiki is insufficient, provenance looks stale, clause boundaries are ambiguous, or the answer must be verified against source text.

## Answer shape

- Separate `Facts`, `Inference`, and `Open Questions`.
- Treat `docs/operations/` as process context, not as live knowledge grounding.
- If the result is a process record, write it under `docs/operations/notes/` instead of `wiki/`.

## Writeback rules

- Update an existing `analysis` page when the question already has a stable durable home.
- Create a new analysis page only when the answer is reusable and not already represented.
- Preserve `source_files`, `source_hashes`, `derived_from`, and `last_verified_run` when raw verification is used.
- Run repository-local verification after any wiki writeback:

```powershell
.\scripts\wiki.ps1 verify
```

## Raw re-verification triggers

- No relevant wiki page matches the question.
- Existing pages disagree or look stale.
- A cross-jurisdiction comparison depends on clause-level wording.
- A source hash or cited source file is missing.

## Collection overlays

- KMVSS: verify Korean source text via explicit file reads when shell output looks corrupted.
- FMVSS: preserve section markers when the answer depends on applicability or scope clauses.
- ECE PDF: keep uncertainty visible when the evidence comes from low-confidence extraction.

## Representative scenario

- KMVSS query writeback: answer a clause-level question for `xml_kmvss`, separate facts from inference, and persist the reusable result as an `analysis` page instead of leaving it in chat.

## Hand-off rule

- Use `wiki-comparison-analysis` when the primary task is cross-jurisdiction comparison rather than a single collection answer.
