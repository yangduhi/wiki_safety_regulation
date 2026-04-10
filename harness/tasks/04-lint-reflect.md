# Task 04 - Lint + Reflect

## Goal

Keep the wiki healthy as it compounds.

## Steps

1. Read `AGENTS.md`, `index.md`, and `docs/operations/notes/operating-rules.md`.
2. Run `.\scripts\wiki.ps1 lint` on Windows, or `make lint`.
3. Inspect the wiki for:
   - duplicates
   - orphans
   - shallow pages
   - stale claims
   - missing high-value pages
4. Repair the smallest high-value set.
5. Regenerate `index.md` if changed.
6. Append one `log.md` entry if changed.
7. Run verify.

## Done when

- structural checks pass
- at least the highest-value issues are repaired or clearly listed
- next investigations are explicit
