"""在庫を報告の行にする部品。"""

import csv
import datetime as dt
import io
from collections.abc import Iterable, Iterator
from typing import Protocol
lazy import json

from stockrep.inventory import Inventory


class Formatter(Protocol):
    """在庫を報告の行にするもの。"""

    def format(
        self,
        inventory: Inventory,
        *,
        until: dt.date | None = None,
        threshold: int | None = None,
    ) -> Iterator[str]: ...


class TextFormatter:
    """人が読む表の形。"""

    def format(
        self,
        inventory: Inventory,
        *,
        until: dt.date | None = None,
        threshold: int | None = None,
    ) -> Iterator[str]:
        if until is not None:
            yield f"{until} 時点の在庫"
        for sku, qty in inventory.items():
            yield f"{sku} {qty:>5}"
        if threshold is not None:
            for sku in inventory.below(threshold):
                yield f"在庫が少ない: {sku}"


class JsonFormatter:
    """品番から在庫数を引く JSON の1行。"""

    def format(
        self,
        inventory: Inventory,
        *,
        until: dt.date | None = None,
        threshold: int | None = None,
    ) -> Iterator[str]:
        yield json.dumps(dict(inventory), ensure_ascii=False)


class CsvFormatter:
    """表計算で開ける CSV。1行目は列の名前。"""

    def format(
        self,
        inventory: Inventory,
        *,
        until: dt.date | None = None,
        threshold: int | None = None,
    ) -> Iterator[str]:
        yield _csv_line(["sku", "quantity"])
        for sku, qty in inventory.items():
            yield _csv_line([sku, qty])


def _csv_line(fields: Iterable[object]) -> str:
    """fields を、CSV の1行（行末の改行なし）にする。"""
    buffer = io.StringIO()
    csv.writer(buffer, lineterminator="").writerow(fields)
    return buffer.getvalue()


FORMATTERS: frozendict[str, Formatter] = frozendict(
    text=TextFormatter(), json=JsonFormatter(), csv=CsvFormatter()
)
