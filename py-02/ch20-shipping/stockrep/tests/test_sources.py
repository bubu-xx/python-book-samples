import datetime as dt
import logging
from pathlib import Path
from unittest.mock import create_autospec

import pytest

from stockrep import (
    ChainedSource,
    CsvSource,
    InvalidRecordError,
    Kind,
    Movement,
    MovementSource,
    SourceError,
)


def test_csv_source_reads_all_rows(csv_path: Path, movements: list[Movement]) -> None:
    assert list(CsvSource(csv_path).movements()) == movements


def test_reads_csv_with_bom(csv_path: Path, movements: list[Movement]) -> None:
    text = csv_path.read_text(encoding="utf-8")
    csv_path.write_text(text, encoding="utf-8-sig")
    assert list(CsvSource(csv_path).movements()) == movements


@pytest.mark.parametrize(
    "text",
    [
        pytest.param(
            "date,sku,warehouse,kind,quantity\n"
            "2026-11-02,MD-1001,tokyo,in,40\n"
            "\n"
            "2026-11-04,MD-1001,tokyo,out,12\n"
            "2026-11-05,MD-1002,osaka,in,25\n",
            id="blank-line",
        ),
        pytest.param(
            "date,sku,warehouse,kind,quantity,memo\n"
            "2026-11-02,MD-1001,tokyo,in,40,\n"
            "2026-11-04,MD-1001,tokyo,out,12,箱が破れていた\n"
            "2026-11-05,MD-1002,osaka,in,25,\n",
            id="extra-column",
        ),
        pytest.param(
            "sku,date,quantity,kind,warehouse\n"
            "MD-1001,2026-11-02,40,in,tokyo\n"
            "MD-1001,2026-11-04,12,out,tokyo\n"
            "MD-1002,2026-11-05,25,in,osaka\n",
            id="other-order",
        ),
    ],
)
def test_reads_csv_written_differently(
    tmp_path: Path, movements: list[Movement], text: str
) -> None:
    path = tmp_path / "movements.csv"
    path.write_text(text, encoding="utf-8")
    assert list(CsvSource(path).movements()) == movements


def test_invalid_row_reports_line_number(broken_csv_path: Path) -> None:
    with pytest.raises(InvalidRecordError, match="^3行目: 知らない倉庫です") as info:
        list(CsvSource(broken_csv_path).movements())
    assert info.value.line == 3
    assert isinstance(info.value.__cause__, ValueError)


def test_missing_file_is_source_error(tmp_path: Path) -> None:
    with pytest.raises(SourceError) as info:
        list(CsvSource(tmp_path / "nothing.csv").movements())
    assert isinstance(info.value.__cause__, FileNotFoundError)


def test_missing_column_is_invalid(tmp_path: Path) -> None:
    path = tmp_path / "typo.csv"
    path.write_text(
        "date,sku,warehouse,kind,qty\n2026-11-02,MD-1001,tokyo,in,40\n",
        encoding="utf-8",
    )
    with pytest.raises(InvalidRecordError, match="^1行目: 列がありません: quantity$"):
        list(CsvSource(path).movements())


def test_short_row_is_invalid(tmp_path: Path) -> None:
    path = tmp_path / "short.csv"
    path.write_text(
        "date,sku,warehouse,kind,quantity\n2026-11-03,MD-1002,tokyo,in\n",
        encoding="utf-8",
    )
    with pytest.raises(InvalidRecordError, match="^2行目: 列が足りません$"):
        list(CsvSource(path).movements())


def test_check_counts_valid_rows(csv_path: Path) -> None:
    assert CsvSource(csv_path).check() == 3


def test_check_reports_every_invalid_row(broken_csv_path: Path) -> None:
    with pytest.RaisesGroup(
        pytest.RaisesExc(InvalidRecordError, match="^3行目: 知らない倉庫です"),
        pytest.RaisesExc(InvalidRecordError, match="^5行目: invalid literal"),
        match="正しくない行が 2 件あります$",
    ):
        CsvSource(broken_csv_path).check()


def test_logs_row_count(csv_path: Path, caplog: pytest.LogCaptureFixture) -> None:
    with caplog.at_level(logging.INFO, logger="stockrep"):
        list(CsvSource(csv_path).movements())
    assert caplog.messages == [f"{csv_path} を読み終えました（3 行）"]


def test_chained_source_keeps_order(
    october_csv_path: Path, csv_path: Path, movements: list[Movement]
) -> None:
    chained = ChainedSource((CsvSource(october_csv_path), CsvSource(csv_path)))
    first, *rest = chained.movements()
    assert first == Movement(dt.date(2026, 10, 30), "MD-1001", "tokyo", Kind.IN, 5)
    assert rest == movements


def test_chained_source_reads_next_after_first(csv_path: Path) -> None:
    later = create_autospec(MovementSource, instance=True)
    later.movements.return_value = []
    stream = ChainedSource((CsvSource(csv_path), later)).movements()
    next(stream)
    later.movements.assert_not_called()
    assert len(list(stream)) == 2
    later.movements.assert_called_once_with()
