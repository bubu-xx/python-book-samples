import datetime as dt
import re

import pytest

from stockrep import Kind, Movement

ROW = {
    "date": "2026-11-02",
    "sku": "MD-1001",
    "warehouse": "tokyo",
    "kind": "in",
    "quantity": "40",
}


def test_from_row_converts_types() -> None:
    m = Movement.from_row(ROW)
    assert m == Movement(dt.date(2026, 11, 2), "MD-1001", "tokyo", Kind.IN, 40)


@pytest.mark.parametrize(
    ("column", "value"),
    [
        pytest.param("date", "2026/11/02", id="date-slash"),
        pytest.param("warehouse", "nagoya", id="unknown-warehouse"),
        pytest.param("kind", "move", id="unknown-kind"),
        pytest.param("quantity", "四十", id="quantity-kanji"),
    ],
)
def test_from_row_rejects_bad_value(column: str, value: str) -> None:
    with pytest.raises(ValueError, match=re.escape(value)):
        Movement.from_row(ROW | {column: value})


@pytest.mark.parametrize(
    ("kind", "expected"), [(Kind.IN, 5), (Kind.OUT, -5)], ids=["in", "out"]
)
def test_signed_quantity(kind: Kind, expected: int) -> None:
    m = Movement(dt.date(2026, 11, 2), "MD-1001", "tokyo", kind, 5)
    assert m.signed_quantity == expected
