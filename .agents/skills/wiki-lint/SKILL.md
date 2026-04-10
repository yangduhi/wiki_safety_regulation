---
name: wiki-lint
description: Audit the persistent wiki for structural and knowledge-quality problems such as duplicates, orphan claims, shallow pages, stale provenance, and missing cross-references. Use when the repository needs deterministic checks plus a focused agentic repair pass.
---

# Wiki lint

## Deterministic pass

Run repository-local checks first:

```powershell
.\scripts\wiki.ps1 lint
```

If you repair anything in `wiki/` or `docs/operations/`, finish with:

```powershell
.\scripts\wiki.ps1 verify
```

## Agentic priority order

1. Repair trust-breaking issues first: layer-boundary violations, stale provenance, and broken structural links.
2. Repair navigation issues next: orphan claims, missing high-value cross-references, and duplicate pages that should merge.
3. Repair weak knowledge quality last: shallow summaries, repeated concepts without their own page, and missing comparison analyses.

## Repair policy

- Fix the minimum high-value set.
- Prefer merge over duplication.
- Keep uncertainty explicit rather than over-normalizing ambiguous material.
- Do not move process records into `wiki/` or live knowledge into `docs/operations/`.

## Collection overlays

- ECE PDF pages deserve extra scrutiny because review defaults are higher and extraction is weaker.
- KMVSS pages may need provenance or encoding checks even when the underlying XML is valid.
- FMVSS pages should stay clause-oriented when link repairs touch claim pages.

## Representative scenario

- ECE lint and verify: review PDF-derived source summaries and claims for stale provenance or shallow evidence, repair the smallest high-value set, then rerun `.\scripts\wiki.ps1 verify`.

## Done

- Deterministic checks pass.
- High-value duplicates, orphans, stale provenance, and cross-reference gaps are either repaired or clearly listed.
- The next recommended investigation is explicit.
