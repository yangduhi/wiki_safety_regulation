from __future__ import annotations

import subprocess
import sys


def test_cli_help_runs() -> None:
    completed = subprocess.run(
        [sys.executable, "-m", "wiki_universal.cli", "--help"],
        capture_output=True,
        text=True,
        check=False,
    )
    assert completed.returncode == 0
    assert "wiki-universal" in completed.stdout
    assert "inspect-collection" in completed.stdout
