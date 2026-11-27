"""在庫の集計と報告。"""

import datetime as dt
from collections.abc import Iterable

from stockrep.models import Movement
from stockrep.sources import MovementSource

type Stock = dict[str, int]


def totals(movements: Iterable[Movement], until: dt.date | None = None) -> Stock:
    """品番ごとの在庫数を返す。until を渡すと、その日までの記録で数える。"""
    stock: Stock = {}
    for m in movements:
        if until is not None and m.date > until:
            continue
        stock[m.sku] = stock.get(m.sku, 0) + m.signed_quantity
    return stock


def low_stock(stock: Stock, threshold: int) -> list[str]:
    """在庫数が threshold より少ない品番を返す。"""
    return [sku for sku, qty in sorted(stock.items()) if qty < threshold]


def report(
    source: MovementSource,
    threshold: int | None = None,
    until: dt.date | None = None,
) -> list[str]:
    """報告の行を作る。until を渡すと、1行目にその日付を書く。"""
    stock = totals(source.movements(), until)
    lines: list[str] = []
    if until is not None:
        lines.append(f"{until} 時点の在庫")
    lines += [f"{sku} {qty:>5}" for sku, qty in sorted(stock.items())]
    if threshold is not None:
        lines += [f"在庫が少ない: {sku}" for sku in low_stock(stock, threshold)]
    return lines
