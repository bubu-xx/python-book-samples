from rich.console import Console
from rich.table import Table

items = [("牛乳", 1, 210), ("卵", 1, 260), ("食パン", 2, 180)]

table = Table(title="買い物メモ")
table.add_column("品目")
table.add_column("個数", justify="right")
table.add_column("金額", justify="right")

total = 0
for name, count, price in items:
    table.add_row(name, str(count), f"{price * count}円")
    total += price * count

console = Console()
console.print(table)
console.print(f"合計 {total}円")
