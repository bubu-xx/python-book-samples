import datetime as dt
from pathlib import Path

import pytest

from stockrep import CsvSource, Inventory, Movement, by_warehouse, read_inventory


def test_behaves_like_a_read_only_mapping() -> None:
    inventory = Inventory({"MD-1002": 9, "MD-1001": 10})
    assert list(inventory) == ["MD-1001", "MD-1002"]
    assert len(inventory) == 2
    assert "MD-1001" in inventory
    assert inventory.get("MD-9999", 0) == 0
    assert inventory == {"MD-1001": 10, "MD-1002": 9}
    with pytest.raises(KeyError):
        inventory["MD-9999"]


def test_keeps_its_own_copy() -> None:
    counts = {"MD-1001": 10}
    inventory = Inventory(counts)
    counts["MD-1001"] = 0
    assert inventory["MD-1001"] == 10


def test_from_movements_until(movements: list[Movement]) -> None:
    inventory = Inventory.from_movements(movements, until=dt.date(2026, 11, 4))
    assert inventory == {"MD-1001": 28}
    assert inventory.below(30) == ["MD-1001"]


def test_by_warehouse_in_code_order(movements: list[Movement]) -> None:
    inventories = by_warehouse(movements)
    assert list(inventories) == ["osaka", "tokyo"]
    assert inventories == {"osaka": {"MD-1002": 25}, "tokyo": {"MD-1001": 28}}


def test_read_inventory_joins_sources(csv_path: Path, october_csv_path: Path) -> None:
    inventory = read_inventory(
        str(october_csv_path), CsvSource(csv_path), until=dt.date(2026, 11, 4)
    )
    assert inventory == {"MD-1001": 33}


def test_read_inventory_needs_a_source() -> None:
    with pytest.raises(ValueError, match="出どころを1つ以上"):
        read_inventory()
