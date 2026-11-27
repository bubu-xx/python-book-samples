import datetime as dt
from pathlib import Path

import pytest

from stockrep import Kind, Movement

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
