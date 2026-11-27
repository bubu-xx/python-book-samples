from pathlib import Path

from stockrep import CsvSource, Movement


def test_csv_source_reads_all_rows(csv_path: Path, movements: list[Movement]) -> None:
    assert list(CsvSource(csv_path).movements()) == movements


def test_reads_csv_with_bom(csv_path: Path, movements: list[Movement]) -> None:
    text = csv_path.read_text(encoding="utf-8")
    csv_path.write_text(text, encoding="utf-8-sig")
    assert list(CsvSource(csv_path).movements()) == movements
