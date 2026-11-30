import csv
import datetime as dt
import sys
from collections.abc import Iterable, Iterator, Mapping
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Protocol

type Stock = dict[str, int]

WAREHOUSES = frozendict(tokyo="東京倉庫", osaka="大阪倉庫")


class Kind(StrEnum):
    """入出庫の別。"""

    IN = "in"
    OUT = "out"


@dataclass(frozen=True, slots=True)
class Movement:
    """入出庫の記録1件。"""

    date: dt.date
    sku: str
    warehouse: str
    kind: Kind
    quantity: int

    @property
    def signed_quantity(self) -> int:
        """在庫を増やす向きを正にした数量。"""
        return self.quantity if self.kind is Kind.IN else -self.quantity

    @classmethod
    def from_row(cls, row: Mapping[str, str]) -> Movement:
        """CSV の1行から作る。"""
        warehouse = row["warehouse"]
        if warehouse not in WAREHOUSES:
            msg = f"知らない倉庫です: {warehouse}"
            raise ValueError(msg)
        return cls(
            date=dt.date.fromisoformat(row["date"]),
            sku=row["sku"],
            warehouse=warehouse,
            kind=Kind(row["kind"]),
            quantity=int(row["quantity"]),
        )


class MovementSource(Protocol):
    """入出庫の記録を出すもの。"""

    def movements(self) -> Iterable[Movement]: ...


@dataclass(frozen=True, slots=True)
class CsvSource:
    """CSV のファイルから記録を読む。"""

    path: Path

    def movements(self) -> Iterator[Movement]:
        with self.path.open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                yield Movement.from_row(row)


def totals(movements: Iterable[Movement]) -> Stock:
    """品番ごとの在庫数を返す。"""
    stock: Stock = {}
    for m in movements:
        stock[m.sku] = stock.get(m.sku, 0) + m.signed_quantity
    return stock


def low_stock(stock: Stock, threshold: int) -> list[str]:
    """在庫数が threshold より少ない品番を返す。"""
    return [sku for sku, qty in sorted(stock.items()) if qty < threshold]


def report(source: MovementSource, threshold: int | None = None) -> list[str]:
    """報告の行を作る。"""
    stock = totals(source.movements())
    lines = [f"{sku} {qty:>5}" for sku, qty in sorted(stock.items())]
    if threshold is not None:
        lines += [f"在庫が少ない: {sku}" for sku in low_stock(stock, threshold)]
    return lines


def main() -> None:
    source = CsvSource(Path(sys.argv[1]))
    threshold = int(sys.argv[2]) if len(sys.argv) > 2 else None
    for line in report(source, threshold):
        print(line)
