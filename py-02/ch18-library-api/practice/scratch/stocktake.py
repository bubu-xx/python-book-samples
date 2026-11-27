"""月末の棚卸しで、在庫が少ない品番を挙げる（経理の森さんのスクリプト）。"""

import stockrep

inventory = stockrep.read_inventory("data/movements.csv", until="2026-11-30")
for sku in inventory.below(30):
    print(sku)
