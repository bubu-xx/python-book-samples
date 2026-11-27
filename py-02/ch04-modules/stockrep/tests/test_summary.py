import datetime as dt
from collections.abc import Iterable

from stockrep import Kind, Movement, low_stock, report, totals


def move(sku: str, kind: Kind, quantity: int) -> Movement:
    return Movement(dt.date(2026, 11, 2), sku, "tokyo", kind, quantity)


def test_out_is_subtracted() -> None:
    movements = [move("MD-1001", Kind.IN, 10), move("MD-1001", Kind.OUT, 3)]
    assert totals(movements) == {"MD-1001": 7}


def test_low_stock_is_below_threshold() -> None:
    stock = {"MD-1001": 10, "MD-1002": 9, "MD-1003": 3}
    assert low_stock(stock, 10) == ["MD-1002", "MD-1003"]


class ListSource:
    def __init__(self, movements: list[Movement]) -> None:
        self._movements = movements

    def movements(self) -> Iterable[Movement]:
        return self._movements


def test_report_accepts_any_source() -> None:
    source = ListSource([move("MD-1001", Kind.IN, 4)])
    assert report(source, threshold=5) == ["MD-1001     4", "在庫が少ない: MD-1001"]
