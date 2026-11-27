"""入出庫の記録を表す型。"""

import datetime as dt
from collections.abc import Mapping
from dataclasses import dataclass
from enum import StrEnum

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
