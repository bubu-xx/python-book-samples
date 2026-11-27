import csv
from collections.abc import Iterable, Iterator
from pathlib import Path


def read_rows(path: Path) -> Iterator[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        yield from csv.DictReader(f)                    # ← 1行ずつ、列の名前をキーにした辞書で渡す


def amounts(rows: Iterable[dict[str, str]]) -> Iterator[tuple[str, int]]:
    for number, row in enumerate(rows, start=2):        # ← 1行目は見出しなので、2行目から数える
        text = row["金額"]
        if not text.isdecimal():
            print(f"  {number}行目を飛ばしました（金額：「{text}」）")
            continue
        yield row["分類"], int(text)                     # ← (分類, 金額) の組を1つずつ渡す


totals: dict[str, int] = {}
for category, amount in amounts(read_rows(Path("kakeibo-nov.csv"))):
    totals[category] = totals.get(category, 0) + amount   # ← 流れてきた1件ずつ積み上げる

ranking = sorted(totals.items(), key=lambda pair: pair[1], reverse=True)
for rank, (category, amount) in enumerate(ranking, start=1):
    name = category.ljust(4, "\u3000")                # ← 全角の空白で4文字にそろえる
    print(f"{rank}位 {name}{amount:>6,} 円")
print(f"合計 {sum(totals.values()):,} 円")
