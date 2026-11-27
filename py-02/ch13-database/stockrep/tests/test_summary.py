import datetime as dt
from collections.abc import Iterable
from operator import attrgetter
from unittest.mock import create_autospec

import pytest
from hypothesis import given
from hypothesis import strategies as st

from stockrep import (
    WAREHOUSES,
    Kind,
    Movement,
    MovementSource,
    daily_net,
    low_stock,
    report,
    totals,
)


def move(sku: str, kind: Kind, quantity: int) -> Movement:
    return Movement(dt.date(2026, 11, 2), sku, "tokyo", kind, quantity)


def test_out_is_subtracted() -> None:
    movements = [move("MD-1001", Kind.IN, 10), move("MD-1001", Kind.OUT, 3)]
    assert totals(movements) == {"MD-1001": 7}


@pytest.mark.parametrize(
    ("threshold", "expected"),
    [(3, []), (4, []), (5, ["MD-1003"]), (11, ["MD-1002", "MD-1003"])],
    ids=["above", "equal", "below", "two-below"],
)
def test_low_stock(threshold: int, expected: list[str]) -> None:
    stock = {"MD-1003": 4, "MD-1001": 11, "MD-1002": 10}
    assert low_stock(stock, threshold) == expected


class ListSource:
    def __init__(self, movements: list[Movement]) -> None:
        self._movements = movements

    def movements(self) -> Iterable[Movement]:
        return self._movements


def test_report_accepts_any_source() -> None:
    source = ListSource([move("MD-1001", Kind.IN, 4)])
    assert report(source, threshold=5) == ["MD-1001     4", "在庫が少ない: MD-1001"]


def test_report_reads_source_once(movements: list[Movement]) -> None:
    source = create_autospec(MovementSource, instance=True)
    source.movements.return_value = movements
    report(source, threshold=30, until=dt.date(2026, 11, 30))
    source.movements.assert_called_once_with()


def test_until_includes_that_day(movements: list[Movement]) -> None:
    assert totals(movements, until=dt.date(2026, 11, 4)) == {"MD-1001": 28}


movement_strategy = st.builds(
    Movement,
    date=st.dates(dt.date(2026, 1, 1), dt.date(2026, 12, 31)),
    sku=st.sampled_from(["MD-1001", "MD-1002", "MD-1003"]),
    warehouse=st.sampled_from(list(WAREHOUSES)),
    kind=st.sampled_from(Kind),
    quantity=st.integers(min_value=1, max_value=1000),
)


@given(st.lists(movement_strategy, min_size=1))
def test_until_last_day_counts_everything(records: list[Movement]) -> None:
    last_day = max(m.date for m in records)
    assert totals(records, until=last_day) == totals(records)


def test_daily_net_sums_each_day() -> None:
    records = [
        move("MD-1001", Kind.IN, 10),
        move("MD-1002", Kind.OUT, 3),
        Movement(dt.date(2026, 11, 4), "MD-1001", "tokyo", Kind.OUT, 2),
    ]
    assert list(daily_net(records)) == [
        (dt.date(2026, 11, 2), 7),
        (dt.date(2026, 11, 4), -2),
    ]


@given(st.lists(movement_strategy))
def test_daily_net_adds_up_to_totals(records: list[Movement]) -> None:
    records.sort(key=attrgetter("date"))
    days = [day for day, _ in daily_net(records)]
    assert days == sorted(set(days))
    assert sum(net for _, net in daily_net(records)) == sum(totals(records).values())
