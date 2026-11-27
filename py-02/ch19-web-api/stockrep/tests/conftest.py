import datetime as dt
import os
from pathlib import Path

import pytest

from stockrep import Kind, Movement


@pytest.fixture(autouse=True)
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """どのテストも、空の一時フォルダの中で、STOCKREP_ の環境変数なしで動かす。"""
    monkeypatch.chdir(tmp_path)
    for key in [k for k in os.environ if k.startswith("STOCKREP_")]:
        monkeypatch.delenv(key)


CSV_TEXT = """\
date,sku,warehouse,kind,quantity
2026-11-02,MD-1001,tokyo,in,40
2026-11-04,MD-1001,tokyo,out,12
2026-11-05,MD-1002,osaka,in,25
"""


@pytest.fixture
def movements() -> list[Movement]:
    """CSV_TEXT と同じ中身の記録。"""
    return [
        Movement(dt.date(2026, 11, 2), "MD-1001", "tokyo", Kind.IN, 40),
        Movement(dt.date(2026, 11, 4), "MD-1001", "tokyo", Kind.OUT, 12),
        Movement(dt.date(2026, 11, 5), "MD-1002", "osaka", Kind.IN, 25),
    ]


@pytest.fixture
def csv_path(tmp_path: Path) -> Path:
    """一時フォルダに置いた、CSV_TEXT と同じ中身の CSV。"""
    path = tmp_path / "movements.csv"
    path.write_text(CSV_TEXT, encoding="utf-8")
    return path


BROKEN_TEXT = """\
date,sku,warehouse,kind,quantity
2026-11-02,MD-1001,tokyo,in,40
2026-11-03,MD-1002,nagoya,in,10
2026-11-04,MD-1001,tokyo,out,12
2026-11-05,MD-1003,osaka,in,十
"""


@pytest.fixture
def broken_csv_path(tmp_path: Path) -> Path:
    """3行目と5行目が正しくない CSV（data/broken.csv と同じ中身）。"""
    path = tmp_path / "broken.csv"
    path.write_text(BROKEN_TEXT, encoding="utf-8")
    return path


OCTOBER_TEXT = """\
date,sku,warehouse,kind,quantity
2026-10-30,MD-1001,tokyo,in,5
"""


@pytest.fixture
def october_csv_path(tmp_path: Path) -> Path:
    """CSV_TEXT より前の日付の記録が、1行だけある CSV。"""
    path = tmp_path / "october.csv"
    path.write_text(OCTOBER_TEXT, encoding="utf-8")
    return path
