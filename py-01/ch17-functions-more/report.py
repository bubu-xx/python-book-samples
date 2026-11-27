from collections.abc import Callable

Record = tuple[str, str, int]   # ← (日付, 項目, 金額) の組に名前を付ける

records: list[Record] = [
    ("11/03", "食費", 1200),
    ("11/01", "交通費", 420),
    ("11/02", "食費", 860),
    ("11/02", "日用品", 650),
    ("11/01", "食費", 980),
]

SORT_KEYS = {                              # ← 並べ方の名前と、キー関数の対応表
    "date": lambda r: r[0],
    "amount": lambda r: r[2],
    "category": lambda r: (r[1], r[0]),    # ← 項目の順、同じ項目なら日付の順
}


def only(category: str) -> Callable[[Record], bool]:   # ← 条件の関数を作って返す
    def match(record: Record) -> bool:
        return record[1] == category                   # ← category を閉じ込めたクロージャ
    return match


def report(
    rows: list[Record],
    *,                                     # ← ここから後ろはキーワード専用
    sort_by: str = "date",
    reverse: bool = False,
    where: Callable[[Record], bool] | None = None,
) -> None:
    if sort_by not in SORT_KEYS:
        print(f"並べ方は {', '.join(SORT_KEYS)} のどれかです")
        return
    chosen = []
    for row in rows:
        if where is None or where(row):    # ← 渡された関数で絞り込む
            chosen.append(row)
    total = 0
    ordered = sorted(chosen, key=SORT_KEYS[sort_by], reverse=reverse)
    for date, category, amount in ordered:
        name = category.ljust(4, "\u3000")  # ← 全角の空白で4文字にそろえる
        print(f"  {date} {name}{amount:>6,} 円")
        total += amount
    print(f"  合計 {total:,} 円（{len(chosen)} 件）")


print("日付の順")
report(records)
print("金額の大きい順")
report(records, sort_by="amount", reverse=True)
print("食費だけ、日付の順")
report(records, where=only("食費"))
print("900円以上だけ、項目の順")
report(records, sort_by="category", where=lambda r: r[2] >= 900)
report(records, sort_by="price")
