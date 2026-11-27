"""ある時点の在庫。"""

import datetime as dt
from collections.abc import Iterable, Iterator, Mapping

from stockrep.models import Movement


class Inventory(Mapping[str, int]):
    """品番ごとの在庫数。作った後は変わらない。品番の順に並ぶ。"""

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
