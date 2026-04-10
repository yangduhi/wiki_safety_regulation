---
name: wiki-collection-onboarding
description: Onboard or validate a source collection by inspecting its shape, proposing or confirming a collection profile, and recording readiness without changing raw sources. Use when a collection needs `inspect-collection`, `propose-profile`, or `apply-profile` workflow support.
---

# Wiki collection onboarding

## Start

- Read `AGENTS.md`, `index.md`, `docs/operations/notes/architecture.md`, and the target collection profile if it already exists.
- Treat this skill as collection readiness work, not as ingest.

## Execute

1. Inspect the collection shape:

```powershell
.\.venv\Scripts\python.exe -m wiki_universal.cli inspect-collection --collection <collection>
```

2. Generate or review a profile proposal:

```powershell
.\.venv\Scripts\python.exe -m wiki_universal.cli propose-profile --collection <collection>
```

3. Apply the profile only when parser mode, language, jurisdiction, and source class are grounded:

```powershell
.\.venv\Scripts\python.exe -m wiki_universal.cli apply-profile --collection <collection>
```

## Raw-source rule

- Never edit `raw/`.
- If files are malformed, unreadable, or strangely encoded, report them in artifacts or operations notes.
- If a profile is missing or obviously wrong, escalate the config change instead of guessing.

## Collection overlays

- FMVSS: expect stable XML section structure and strong clues for clause extraction.
- KMVSS: separate parsing success from shell rendering quality; encoding artifacts do not justify changing raw files.
- ECE PDF: keep review defaults high and document any extraction risk in the readiness summary.

## Representative scenario

- Validate `xml_kmvss` collection readiness by running inspect and propose-profile, confirm that malformed or oddly rendered files stay in reports, and only then apply the profile.

## Done

- Collection shape is documented.
- Profile readiness is explicit.
- Any malformed-source or parser ambiguity is visible to the parent agent.
