import logging
from pathlib import Path

import pytest

from stockrep import CsvSource, InvalidRecordError, Movement, SourceError


def test_csv_source_reads_all_rows(csv_path: Path, movements: list[Movement]) -> None:
    assert list(CsvSource(csv_path).movements()) == movements


def test_reads_csv_with_bom(csv_path: Path, movements: list[Movement]) -> None:
    text = csv_path.read_text(encoding="utf-8")
    csv_path.write_text(text, encoding="utf-8-sig")
    assert list(CsvSource(csv_path).movements()) == movements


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
    with pytest.raises(InvalidRecordError, match="^2行目: 列がありません: quantity$"):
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
