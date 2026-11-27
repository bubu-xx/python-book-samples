"""在庫の集計と報告。"""

from collections.abc import Iterable

from stockrep.models import Movement
from stockrep.sources import MovementSource

type Stock = dict[str, int]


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
