"""入出庫の記録を表す型。"""

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

WAREHOUSES = frozendict(tokyo="東京倉庫", osaka="大阪倉庫")

# 記録の CSV に要る列の名前。Movement.from_fields() は、この順に値を受け取る。
COLUMNS = ("date", "sku", "warehouse", "kind", "quantity")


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
        """CSV の1行（列の名前から値を引く辞書）から作る。"""
        return cls.from_fields(*(row[name] for name in COLUMNS))

    @classmethod
    def from_fields(
        cls, date: str, sku: str, warehouse: str, kind: str, quantity: str
    ) -> Movement:
        """CSV の1行の値を、COLUMNS の順に受け取って作る。"""
        if warehouse not in WAREHOUSES:
            msg = f"知らない倉庫です: {warehouse}"
            raise ValueError(msg)
        return cls(
            dt.date.fromisoformat(date), sku, warehouse, Kind(kind), int(quantity)
        )
