import datetime as dt

import pytest

from stockrep import FORMATTERS, Inventory

INVENTORY = Inventory({"MD-1002": 25, "MD-1001": 28})


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("text", ["2026-11-30 時点の在庫", "MD-1001    28", "MD-1002    25"]),
        ("json", ['{"MD-1001": 28, "MD-1002": 25}']),
        ("csv", ["sku,quantity", "MD-1001,28", "MD-1002,25"]),
    ],
    ids=["text", "json", "csv"],
)
def test_formats(name: str, expected: list[str]) -> None:
    lines = FORMATTERS[name].format(INVENTORY, until=dt.date(2026, 11, 30))
    assert list(lines) == expected


def test_text_tells_low_stock() -> None:
    lines = FORMATTERS["text"].format(INVENTORY, threshold=26)
    assert list(lines) == ["MD-1001    28", "MD-1002    25", "在庫が少ない: MD-1002"]


def test_csv_quotes_comma_in_sku() -> None:
    lines = FORMATTERS["csv"].format(Inventory({"MD,1001": 3}))
    assert list(lines) == ["sku,quantity", '"MD,1001",3']
