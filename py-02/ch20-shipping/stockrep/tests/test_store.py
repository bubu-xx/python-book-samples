import datetime as dt
from collections.abc import Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest

from stockrep import Kind, Movement, SourceError, StoreError
from stockrep.errors import DuplicateMovementError
from stockrep.store import Keyed, MovementStore


def movement(day: int, quantity: int = 10) -> Movement:
    """11月 day 日に、MD-1001 を東京倉庫に quantity 個入れた記録。"""
    return Movement(dt.date(2026, 11, day), "MD-1001", "tokyo", Kind.IN, quantity)


def days(store: MovementStore) -> list[int]:
    """保存した記録の日を、出てきた順に並べる。"""
    return [m.date.day for m in store.movements()]


def test_records_come_back_in_date_order(tmp_path: Path) -> None:
    path = tmp_path / "test.db"
    records = [("T-3", movement(14)), ("T-1", movement(12)), ("T-2", movement(13))]
    with MovementStore(path) as store:
        store.save(records)
    with MovementStore(path) as store:
        assert days(store) == [12, 13, 14]


def test_two_warehouses_come_back_in_date_order(tmp_path: Path) -> None:
    osaka = Movement(dt.date(2026, 11, 13), "MD-1003", "osaka", Kind.IN, 5)
    records = [("T-1", movement(12)), ("O-1", osaka), ("T-2", movement(14))]
    with MovementStore(tmp_path / "test.db") as store:
        store.save(records)
        assert days(store) == [12, 13, 14]


def test_same_id_is_saved_once(tmp_path: Path) -> None:
    with MovementStore(tmp_path / "test.db") as store:
        store.save([("T-1", movement(12, quantity=30))])
        store.save([("T-1", movement(12, quantity=28))])
        assert list(store.movements()) == [movement(12, quantity=28)]


def test_failure_keeps_committed_batches(tmp_path: Path) -> None:
    def records() -> Iterator[Keyed]:
        for day in [11, 12, 13]:
            yield f"T-{day}", movement(day)
        msg = "倉庫の Web API が使えません"
        raise SourceError(msg)

    with MovementStore(tmp_path / "test.db") as store:
        with pytest.raises(SourceError):
            store.save(records(), batch_size=2)
        assert days(store) == [11, 12]


def test_bad_record_rolls_back_its_batch(tmp_path: Path) -> None:
    records = [(f"T-{day}", movement(day)) for day in [11, 12, 13]]
    records.append(("T-14", movement(14, quantity=0)))
    with MovementStore(tmp_path / "test.db") as store:
        with pytest.raises(StoreError, match="CHECK constraint failed: quantity > 0"):
            store.save(records, batch_size=2)
        assert days(store) == [11, 12]


def test_missing_database_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "nothing.db"
    with pytest.raises(StoreError, match="^データベースがありません"):
        MovementStore(path, create=False)
    assert not path.exists()


def test_broken_file_is_an_error(tmp_path: Path) -> None:
    path = tmp_path / "broken.db"
    path.write_text("データベースではない\n", encoding="utf-8")
    with pytest.raises(StoreError, match="file is not a database"):
        MovementStore(path)


def test_store_is_used_in_one_thread(tmp_path: Path) -> None:
    with MovementStore(tmp_path / "test.db") as store:
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(store.save, [("T-1", movement(12))])
        with pytest.raises(StoreError, match="same thread"):
            future.result()


def test_add_refuses_same_id(tmp_path: Path) -> None:
    with MovementStore(tmp_path / "test.db") as store:
        store.add("T-1", movement(12))
        with pytest.raises(DuplicateMovementError, match="T-1"):
            store.add("T-1", movement(13))
        assert store.get("T-1") == movement(12)
        assert store.get("T-9") is None


def test_pages_follow_date_order(tmp_path: Path) -> None:
    records = [("T-3", movement(14)), ("T-1", movement(12)), ("T-2", movement(12))]
    with MovementStore(tmp_path / "test.db") as store:
        store.save(records)
        assert [i for i, _ in store.page(limit=2)] == ["T-1", "T-2"]
        assert [i for i, _ in store.page(after="T-2", limit=2)] == ["T-3"]
        with pytest.raises(ValueError, match="記録がありません: T-9"):
            store.page(after="T-9", limit=2)
