import csv
import sys
from collections.abc import Iterable, Mapping

type Stock = dict[str, int]


def totals(rows: Iterable[Mapping[str, str]]) -> Stock:
    """入出庫の行を受け取り、品番ごとの在庫数を返す。"""
    stock: Stock = {}
    for row in rows:
        qty = int(row["quantity"])
        if row["kind"] == "out":
            qty = -qty
        stock[row["sku"]] = stock.get(row["sku"], 0) + qty
    return stock


def low_stock(stock: Stock, threshold: int) -> list[str]:
    """在庫数が threshold より少ない品番を返す。"""
    return [sku for sku, qty in sorted(stock.items()) if qty < threshold]
