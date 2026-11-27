import datetime as dt
from collections.abc import Iterable
from unittest.mock import create_autospec

import pytest
from hypothesis import given
from hypothesis import strategies as st

import stockrep
from stockrep import (
    WAREHOUSES,
    Inventory,
    Kind,
    Movement,
    MovementSource,
    daily_net,
    read_inventory,
)


def move(sku: str, kind: Kind, quantity: int) -> Movement:
    return Movement(dt.date(2026, 11, 2), sku, "tokyo", kind, quantity)


def test_out_is_subtracted() -> None:
    movements = [move("MD-1001", Kind.IN, 10), move("MD-1001", Kind.OUT, 3)]
    assert Inventory.from_movements(movements) == {"MD-1001": 7}


@pytest.mark.parametrize(
    ("threshold", "expected"),
    [(3, []), (4, []), (5, ["MD-1003"]), (11, ["MD-1002", "MD-1003"])],
    ids=["above", "equal", "below", "two-below"],
)
def test_below(threshold: int, expected: list[str]) -> None:
    inventory = Inventory({"MD-1003": 4, "MD-1001": 11, "MD-1002": 10})
    assert inventory.below(threshold) == expected


class ListSource:
    def __init__(self, movements: list[Movement]) -> None:
        self._movements = movements

    def movements(self) -> Iterable[Movement]:
        return self._movements


def test_read_inventory_accepts_any_source() -> None:
    source = ListSource([move("MD-1001", Kind.IN, 4)])
    assert read_inventory(source) == {"MD-1001": 4}


def test_read_inventory_reads_source_once(movements: list[Movement]) -> None:
    source = create_autospec(MovementSource, instance=True)
    source.movements.return_value = movements
    read_inventory(source, until=dt.date(2026, 11, 30))
    source.movements.assert_called_once_with()


def test_until_includes_that_day(movements: list[Movement]) -> None:
    inventory = Inventory.from_movements(movements, until=dt.date(2026, 11, 4))
    assert inventory == {"MD-1001": 28}


def test_old_functions_still_work_but_warn(movements: list[Movement]) -> None:
    with pytest.deprecated_call(match="1.0.0 で取り除く"):
        stock = stockrep.totals(movements)  # type: ignore[deprecated]
    assert stock == {"MD-1001": 28, "MD-1002": 25}
    with pytest.deprecated_call(match=r"Inventory\.below\(\)"):
        assert stockrep.low_stock(stock, 26) == ["MD-1002"]  # type: ignore[deprecated]
    with pytest.deprecated_call(match="FORMATTERS"):
        lines = stockrep.report(ListSource(movements), 26)  # type: ignore[deprecated]
    assert lines[-1] == "在庫が少ない: MD-1002"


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
    everything = Inventory.from_movements(records)
    assert Inventory.from_movements(records, until=last_day) == everything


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
    days = [day for day, _ in daily_net(records)]
    assert days == sorted(set(days))
    total = sum(Inventory.from_movements(records).values())
    assert sum(net for _, net in daily_net(records)) == total
