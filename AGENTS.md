# Universal Wiki Repository Contract

## Mission

Turn raw source files into a persistent, interlinked markdown wiki that compounds over time.

This repository is a durable knowledge artifact, not a chat transcript archive.
The live knowledge layer is specifically for compounding automotive safety regulation knowledge across Korea, Europe, and the United States.

## Read order for every session

1. `AGENTS.md`
2. `index.md`
3. `docs/operations/notes/architecture.md`
4. `docs/operations/notes/operating-rules.md`
5. relevant pages in `wiki/`
6. only then the minimum necessary files in `raw/`

Use progressive disclosure. Start broad, then narrow.

## Hard invariants

1. `raw/` is immutable.
   - Humans add source files.
   - Agents may read files under `raw/`.
   - Agents must not edit, rename, move, or delete files under `raw/`.

2. `wiki/` is the mutable synthesis layer.
   - All durable knowledge lives under `wiki/`.
   - Only compounding automotive safety regulation knowledge belongs under `wiki/`.
   - `wiki/analyses/` is reserved for reusable regulatory synthesis such as comparisons, requirement mapping, and grounded legal interpretation.
   - Durable knowledge must not live only in chat.

3. `docs/operations/` is the management layer.
   - Architecture notes, process explanations, onboarding records, environment setup, Git setup, audit notes, session recaps, implementation planning, and other operational material live under `docs/operations/`.
   - Do not store management records under `wiki/`.

4. `index.md` is the wiki entrypoint.
   - Read it before deeper page reads.
   - Regenerate it whenever live wiki pages are added or materially updated.

5. `log.md` is append-only.
   - Add one entry for each wiki-changing ingest, query writeback, or lint repair action.
   - Root `log.md` is for knowledge-layer changes only.

6. `docs/operations/INDEX.md` and `docs/operations/LOG.md` are canonical for operations records.

7. Provenance is mandatory.
   - Every non-template page must have common frontmatter.
   - Pages that reference source material should keep `source_files` and `source_hashes` accurate.

8. Facts, inference, and open questions must stay separated.
   - Do not present inference as settled fact.
   - Mark uncertainty explicitly.

9. Prefer merge over duplication.
   - Update an existing page if it already covers the topic.
   - Do not create near-duplicate pages when a merge is possible.

10. Run verify before stopping on write tasks.
   - `.\scripts\wiki.ps1 verify` on Windows
   - `make verify` where available

## Page taxonomy

Use these page types unless the repository contract is intentionally extended:

- `source-summary` -> `wiki/sources/`
- `concept` -> `wiki/concepts/`
- `entity` -> `wiki/entities/`
- `claim` -> `wiki/claims/`
- `analysis` -> `wiki/analyses/`

## Common frontmatter contract

Every non-template page in `wiki/` must have:

- `record_layer`
- `id`
- `type`
- `title`
- `summary`
- `status`
- `created`
- `updated`
- `domains`
- `tags`
- `confidence`
- `review_required`

Recommended optional fields:

- `aliases`
- `source_files`
- `source_hashes`
- `derived_from`
- `source_classes`
- `last_verified_run`

## Source layout

Place source material under:

- `raw/collections/<collection_id>/`

Optional side metadata may live under:

- `raw/collections/<collection_id>/metadata/`

Do not normalize or rename user-provided files unless the human explicitly asks.

## Workflow: ingest

1. Read `AGENTS.md`, `index.md`, and relevant templates.
2. Inspect the minimum required source files under `raw/`.
3. Compute source hashes with `python harness/scripts/hash_file.py <raw-path>`.
4. Create or update one `source-summary` page per meaningful source unit.
5. Update the minimum affected `concept`, `entity`, `claim`, or `analysis` pages.
6. Regenerate `index.md`.
7. Append one `log.md` entry.
8. Rebuild `docs/operations/INDEX.md` or `docs/operations/LOG.md` only if operations records changed.
9. Run verify.

## Workflow: query + writeback

1. Read `index.md` first.
2. Read the minimum relevant wiki pages.
3. Read raw files only if the wiki is insufficient or needs verification.
4. Produce the answer with facts, inference, and open questions separated.
5. If the result is reusable domain knowledge, write it back as a new or updated `analysis` page.
6. If the result is repo/process/project chatter rather than domain knowledge, write it under `docs/operations/notes/` instead.
7. If `wiki/` changed, regenerate `index.md`, append `log.md`, and run verify.
8. If `docs/operations/` changed, rebuild `docs/operations/INDEX.md`, append `docs/operations/LOG.md`, and run verify.

## Workflow: lint + reflect

1. Run the deterministic harness.
2. Look for:
   - missing frontmatter
   - broken wikilinks
   - stale provenance
   - duplicates
   - orphaned pages
   - shallow pages
   - repeated concepts or entities that should have their own page
   - layer boundary violations between `wiki/` and `docs/operations/`
3. Repair the minimum high-value set.
4. Regenerate `index.md` and append `log.md` if the wiki changed.
5. Rebuild `docs/operations/INDEX.md` and append `docs/operations/LOG.md` if operations records changed.
6. Run verify.

## Writing rules

- Use concise, information-dense markdown.
- Keep claims grounded in visible evidence.
- Prefer stable page titles once linked.
- Archive or supersede obsolete pages instead of silently deleting knowledge.
- If a page is borderline between knowledge and management, prefer `docs/operations/`.
- Do not file project understanding, setup notes, Git workflow notes, or session management into `wiki/analyses/`.

## Done when

A write task is complete only when all of the following are true:

- the requested deliverable exists
- the durable wiki record has been updated where needed
- `index.md` and `log.md` are current after wiki changes
- `docs/operations/INDEX.md` and `docs/operations/LOG.md` are current after operations changes
- `.\scripts\wiki.ps1 verify` or `make verify` passes
- unresolved risk is surfaced in the final summary
