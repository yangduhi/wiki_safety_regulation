---
name: wiki-comparison-analysis
description: Compare FMVSS, KMVSS, and ECE claims, concepts, or source summaries and preserve the reusable result as a durable analysis. Use when the main task is cross-jurisdiction comparison rather than single-source ingest or single-collection Q&A.
---

# Wiki comparison analysis

## Scope

- Start from `index.md` and the smallest relevant page set across `wiki/sources/`, `wiki/claims/`, and `wiki/analyses/`.
- Default comparison unit to the claim or clause unless the user or existing page structure requires a broader unit.

## Execute

1. Gather the minimum relevant pages across jurisdictions.
2. Read raw files only when equivalence or contradiction depends on source wording.
3. Separate `Facts`, `Inference`, and `Open Questions`.
4. Write back a reusable `analysis` page when the comparison is non-trivial.

## Comparison rules

- Do not mark claims as equivalent just because they cover the same topic.
- Keep applicability conditions, thresholds, and test-method differences visible.
- Prefer updating an existing comparison analysis over creating near-duplicates.

## Persistence rule

- If you write back to `wiki/`, refresh `index.md`, append one `log.md` entry, and run:

```powershell
.\scripts\wiki.ps1 verify
```

## Representative scenario

- Compare an FMVSS controls-and-displays requirement against the closest KMVSS and ECE material, state what is directly evidenced, what is inferred, and what remains unresolved before saving the result as an analysis page.
