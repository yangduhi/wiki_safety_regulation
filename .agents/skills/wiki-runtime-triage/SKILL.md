---
name: wiki-runtime-triage
description: Diagnose repository runtime and verification problems such as bootstrap issues, interpreter mismatches, missing dependencies, verify failures, and encoding anomalies. Use when the wiki workflow is blocked by environment or command execution problems.
---

# Wiki runtime triage

## Start

- Confirm the repository root and prefer repository-local commands over system-wide commands.
- Reproduce the failure with the smallest command that still shows the problem.

## Standard commands

```powershell
.\scripts\bootstrap.ps1
.\.venv\Scripts\python.exe -m pytest -q
.\scripts\wiki.ps1 lint
.\scripts\wiki.ps1 verify
```

## Classification

1. Bootstrap or dependency issue: virtual environment missing, package import failure, or editable install missing.
2. Interpreter mismatch: system `python` behaves differently from `.\.venv\Scripts\python.exe`.
3. Harness failure: frontmatter, links, provenance, or layer-boundary scripts fail.
4. Encoding or rendering issue: shell output looks broken even though explicit file reads succeed.

## Known pitfall

- `python -m pytest -q` can fail with `ModuleNotFoundError: fitz` while `.\.venv\Scripts\python.exe -m pytest -q` succeeds. Treat that as an interpreter-path problem first, not as a reason to rewrite tests or raw files.

## Repair rule

- Prefer the smallest fix that restores the standard repository command path.
- Never modify `raw/` while debugging runtime or encoding issues.
- When the issue is documentation or workflow drift, update the relevant agent or skill contract so the next run avoids the same trap.

## Representative scenario

- Environment triage: reproduce a `fitz` import failure from system Python, switch to `.\.venv\Scripts\python.exe`, confirm tests pass there, and document the repository-local command as the supported path.
