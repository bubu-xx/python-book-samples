"""ある時点の在庫。"""

import datetime as dt
import os
from collections.abc import Iterable, Iterator, Mapping
from pathlib import Path

from stockrep.models import Movement
from stockrep.sources import ChainedSource, CsvSource, MovementSource


class Inventory(Mapping[str, int]):
    """品番ごとの在庫数。作った後は変わらない。品番の順に並ぶ。

    辞書と同じように読める。

    >>> inventory = Inventory({"MD-1002": 9, "MD-1001": 30})
    >>> inventory
    Inventory({'MD-1001': 30, 'MD-1002': 9})
    >>> inventory["MD-1002"], len(inventory)
    (9, 2)
    >>> inventory.below(10)
    ['MD-1002']
    """

    __slots__ = ("_counts",)

    def __init__(self, counts: Mapping[str, int] | None = None) -> None:
        self._counts = dict(sorted((counts or {}).items()))

    @classmethod
    def from_movements(
        cls, movements: Iterable[Movement], until: dt.date | None = None
    ) -> Inventory:
        """記録を数えて作る。until を渡すと、その日までの記録で数える。"""
        counts: dict[str, int] = {}
        for m in up_to(movements, until):
            counts[m.sku] = counts.get(m.sku, 0) + m.signed_quantity
        return cls(counts)

    def __getitem__(self, sku: str) -> int:
        return self._counts[sku]

    def __iter__(self) -> Iterator[str]:
        return iter(self._counts)

    def __len__(self) -> int:
        return len(self._counts)

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self._counts!r})"

    def below(self, threshold: int) -> list[str]:
        """在庫数が threshold より少ない品番を、品番の順に返す。"""
        return [sku for sku, qty in self._counts.items() if qty < threshold]


def up_to(movements: Iterable[Movement], until: dt.date | None) -> Iterator[Movement]:
    """until より後の記録を除いて流す。until が None なら、全部を流す。"""
    return (m for m in movements if until is None or m.date <= until)


def by_warehouse(
    movements: Iterable[Movement], until: dt.date | None = None
) -> dict[str, Inventory]:
    """倉庫ごとの在庫を、倉庫のコードの順に返す。"""
    counts: dict[str, dict[str, int]] = {}
    for m in up_to(movements, until):
        per_sku = counts.setdefault(m.warehouse, {})
        per_sku[m.sku] = per_sku.get(m.sku, 0) + m.signed_quantity
    return {warehouse: Inventory(counts[warehouse]) for warehouse in sorted(counts)}


def read_inventory(
    *sources: str | os.PathLike[str] | MovementSource, until: dt.date | None = None
) -> Inventory:
    """CSV のファイルや記録の出どころから、品番ごとの在庫を数える。

    sources には、CSV のファイルのパスか、movements() を持つ出どころを、
    1つ以上渡す。いくつも渡すと、渡した順につないで数える。until を渡すと、
    その日までの記録で数える。

    出どころを1つも渡さなければ ValueError を送出する。記録を読めなければ
    SourceError を、正しくない行があれば InvalidRecordError を送出する
    （どちらも StockrepError の子）。
    """
    if not sources:
        msg = "出どころを1つ以上渡してください"
        raise ValueError(msg)
    chained = ChainedSource(tuple(_as_source(s) for s in sources))
    return Inventory.from_movements(chained.movements(), until)


def _as_source(source: str | os.PathLike[str] | MovementSource) -> MovementSource:
    """パスなら CsvSource にし、出どころならそのまま返す。"""
    if isinstance(source, str | os.PathLike):
        return CsvSource(Path(source))
    return source
