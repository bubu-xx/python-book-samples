import datetime as dt

import pytest

from stockrep import Kind, Movement, totals


@pytest.fixture(scope="module")
def shared() -> list[Movement]:
    return [Movement(dt.date(2026, 11, 2), "MD-1001", "tokyo", Kind.IN, 40)]


def test_add_shipment(shared: list[Movement]) -> None:
    shared.append(Movement(dt.date(2026, 11, 4), "MD-1001", "tokyo", Kind.OUT, 12))
    assert totals(shared) == {"MD-1001": 28}


def test_total(shared: list[Movement]) -> None:
    assert totals(shared) == {"MD-1001": 40}
