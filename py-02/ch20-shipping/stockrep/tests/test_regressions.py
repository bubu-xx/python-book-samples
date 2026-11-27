"""知らせを受けて直した不具合を、もう一度起こさないためのテスト。"""

import datetime as dt
from pathlib import Path

import pytest

from stockrep import Kind, Movement, cli
from stockrep.store import MovementStore

# 症状が出る、いちばん小さな組み合わせ（大阪に2日分、東京に1日分）
RECORDS = (
    ("O-1", Movement(dt.date(2026, 11, 12), "MD-1003", "osaka", Kind.IN, 20)),
    ("O-2", Movement(dt.date(2026, 11, 13), "MD-1003", "osaka", Kind.OUT, 6)),
    ("T-1", Movement(dt.date(2026, 11, 12), "MD-1001", "tokyo", Kind.IN, 30)),
)


def test_daily_from_db_lists_each_day_once(capsys: pytest.CaptureFixture[str]) -> None:
    """2026-11 の知らせ：倉庫が2つあると、report --db --daily に同じ日が2回出た。"""
    with MovementStore(Path("stockrep.db")) as store:
        store.save(RECORDS)
    assert cli.main(["report", "--db", "--daily", "--until", "2026-11-30"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert lines == ["2026-11-12    +50", "2026-11-13     -6"]


def test_report_to_missing_folder(
    csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    """2026-11 の知らせ：report -o の書く先のフォルダがないと、トレースバックで止まった。"""
    out = Path("reports", "2026-11.txt")
    assert cli.main(["report", str(csv_path), "-o", str(out)]) == 1
    err = capsys.readouterr().err
    assert err.startswith(f"stockrep: ファイルに書けません: {out}（")
    assert not Path("reports").exists()
