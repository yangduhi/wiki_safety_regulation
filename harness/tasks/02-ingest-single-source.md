# Task 02 - Ingest a Single Source

## Goal

Turn one or more raw files into durable wiki updates.

## Steps

1. Read `AGENTS.md`, `index.md`, and relevant templates.
2. Inspect the minimum required source files.
3. Classify the source type.
4. Compute the hash with `python harness/scripts/hash_file.py <RAW_PATH>`.
5. Create or update one `source-summary` page.
6. Update affected `concept`, `entity`, `claim`, or `analysis` pages.
7. Regenerate `index.md`.
8. Append one `log.md` entry.
9. Run `.\scripts\wiki.ps1 verify` on Windows, or `make verify`.

## Done when

- the source has one durable summary page
- downstream pages were updated if necessary
- index and log are current
- verify passes
