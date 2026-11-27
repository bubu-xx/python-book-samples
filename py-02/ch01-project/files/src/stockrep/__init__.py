import csv
import sys


def totals(rows):
    """入出庫の行を受け取り、品番ごとの在庫数を返す。"""
    stock = {}
    for row in rows:
        qty = int(row["quantity"])
        if row["kind"] == "out":
            qty = -qty
        stock[row["sku"]] = stock.get(row["sku"], 0) + qty
    return stock


def main():
    path = sys.argv[1]
    with open(path, encoding="utf-8", newline="") as f:
        stock = totals(csv.DictReader(f))
    for sku, qty in sorted(stock.items()):
        print(f"{sku} {qty:>5}")
