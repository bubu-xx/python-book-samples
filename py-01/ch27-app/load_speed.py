import csv
import io
import timeit
from datetime import date


def make_csv(n: int) -> str:
    """n 件の記録を書いた CSV の文字列を作る。"""
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["day", "category", "amount", "memo"])
    for i in range(n):
        writer.writerow(
            [f"2026-{i % 12 + 1:02}-{i % 28 + 1:02}", "食費", 1000 + i % 500, ""]
        )
    return buf.getvalue()


def load(text: str) -> list[tuple[date, str, int]]:
    """CSV の文字列を読み、1行ずつ日付と金額に直す。"""
    rows = csv.DictReader(io.StringIO(text))
    return [
        (date.fromisoformat(r["day"]), r["category"], int(r["amount"])) for r in rows
    ]


for n in [10_000, 100_000]:
    text = make_csv(n)
    seconds = timeit.timeit(lambda: load(text), number=1)
    print(f"{n:>7} 件：{seconds * 1000:6.1f} ミリ秒")
