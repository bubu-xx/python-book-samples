import datetime as dt
import subprocess
import sys
from pathlib import Path

import pytest

from stockrep import cli


def test_main_uses_today_by_default(
    csv_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "today", lambda: dt.date(2026, 11, 3))
    cli.main([str(csv_path)])
    assert capsys.readouterr().out == "2026-11-03 時点の在庫\nMD-1001    40\n"


@pytest.mark.slow
def test_runs_as_a_command(csv_path: Path) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "stockrep", str(csv_path), "--until", "2026-11-30"],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert result.stdout == "2026-11-30 時点の在庫\nMD-1001    28\nMD-1002    25\n"


def test_main_json(csv_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main([str(csv_path), "--until", "2026-11-30", "--json"])
    assert capsys.readouterr().out == '{"MD-1001": 28, "MD-1002": 25}\n'
