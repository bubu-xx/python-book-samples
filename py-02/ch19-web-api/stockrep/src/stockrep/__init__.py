"""みどり商会の在庫の記録を集計する。

公開の API は、このパッケージから import できる名前（__all__ に並べた名前）だけ。
stockrep.inventory のようなモジュールから直接 import した名前は、予告なく変わる
ことがある。
"""

from stockrep.errors import (
    DuplicateMovementError,
    InvalidRecordError,
    InvalidResponseError,
    SettingsError,
    SourceError,
    StockrepError,
    StoreError,
)
from stockrep.formatters import FORMATTERS, Formatter
from stockrep.inventory import Inventory, by_warehouse, read_inventory
from stockrep.models import WAREHOUSES, Kind, Movement
from stockrep.sources import ChainedSource, CsvSource, MovementSource
from stockrep.summary import Stock, daily_net, low_stock, report, totals  # type: ignore[deprecated]

__all__ = [
    "FORMATTERS",
    "WAREHOUSES",
    "ChainedSource",
    "CsvSource",
    "DuplicateMovementError",
    "Formatter",
    "InvalidRecordError",
    "InvalidResponseError",
    "Inventory",
    "Kind",
    "Movement",
    "MovementSource",
    "SettingsError",
    "SourceError",
    "Stock",
    "StockrepError",
    "StoreError",
    "by_warehouse",
    "daily_net",
    "low_stock",
    "read_inventory",
    "report",
    "totals",
]
