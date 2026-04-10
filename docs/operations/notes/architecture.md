---
record_layer: operations
id: operations-architecture
title: Repository Architecture
summary: Describes the four-layer architecture for the regulatory wiki system.
status: active
created: 2026-04-10
updated: 2026-04-10
tags:
  - operations
  - architecture
---

# Repository Architecture

## Summary

The repository is organized into four layers:

1. `raw/` for immutable regulatory source collections
2. `artifacts/` for run-scoped machine outputs
3. `wiki/` for live knowledge only
4. `docs/operations/` for architecture, onboarding, audits, and management notes

This matches the LLM Wiki pattern:

- immutable raw sources
- a persistent wiki that sits between raw documents and questions
- a schema/control layer that tells the LLM how to maintain the wiki

## Codex Role

Codex operates as the maintainer of the wiki and the producer of operations records, but the two layers must remain separated.

## Regulatory Collection Model

Current collections:

- `pdf_ece`
- `xml_fmvss`
- `xml_kmvss`

Each collection gets its own profile and parser mode, but the resulting live knowledge is compiled into one wiki.

## Retrieval Model

- Read `index.md` first
- Drill into live wiki pages only
- Exclude `docs/operations/` from knowledge grounding
- Write durable query results back into the live knowledge analysis layer when they compound the knowledge base
