---
record_layer: operations
id: operations-rules
title: Operating Rules
summary: Defines ingest, query, lint, and verification rules for the regulatory wiki repository.
status: active
created: 2026-04-10
updated: 2026-04-10
tags:
  - operations
  - rules
---

# Operating Rules

## Ingest

- ingest starts from one collection at a time
- source files remain immutable
- one source file produces one `source-summary`
- clause-like units are materialized as `claim` pages
- `index.md` and root `log.md` track only live knowledge changes

## Query

- query grounding reads `index.md` first
- only `wiki/` pages are eligible for live knowledge retrieval
- durable domain answers become knowledge analysis pages
- repo understanding, onboarding, environment setup, Git setup, audits, and implementation planning become `docs/operations/notes/` records
- do not save repo or process chatter into the live knowledge layer
- this keeps exploration cumulative instead of rediscovering raw documents from scratch every time

## Lint

- run deterministic checks first
- inspect contradictions, orphan claims, missing cross-references, stale summaries, and layer-boundary violations

## Verify

Verify must include:

- frontmatter
- wikilinks
- provenance
- layer boundaries
- root index generation
- operations index generation
