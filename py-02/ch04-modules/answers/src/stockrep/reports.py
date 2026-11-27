"""報告の行を作る。"""

from stockrep.sources import MovementSource
from stockrep.summary import low_stock, totals


def report(source: MovementSource, threshold: int | None = None) -> list[str]:
    """報告の行を作る。"""
    stock = totals(source.movements())
    lines = [f"{sku} {qty:>5}" for sku, qty in sorted(stock.items())]
    if threshold is not None:
        lines += [f"在庫が少ない: {sku}" for sku in low_stock(stock, threshold)]
    return lines
