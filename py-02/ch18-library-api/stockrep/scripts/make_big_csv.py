"""測るための大きな CSV を作る。乱数の種を決めてあるので、何度作っても同じ中身になる。

    uv run python scripts/make_big_csv.py 出力.csv [--rows 行数]

記録は 2026年1月1日から12月31日まで、日付の順に並ぶ。品番は MD-1000〜MD-2999。
"""

import argparse
import csv
import datetime as dt
import random
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="測るための大きな CSV を作る")
    parser.add_argument("output", type=Path, help="書き出す CSV")
    parser.add_argument("--rows", type=int, default=500_000, help="記録の行数")
    args = parser.parse_args()
    rng = random.Random(2026)  # noqa: S311  # 測るためのデータを作るだけで、暗号には使わない
    first = dt.date(2026, 1, 1)
    with args.output.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "sku", "warehouse", "kind", "quantity"])
        for n in range(args.rows):
            day = first + dt.timedelta(days=n * 365 // args.rows)
            sku = f"MD-{rng.randrange(1000, 3000)}"
            warehouse = rng.choice(["tokyo", "osaka"])
            kind = "in" if rng.random() < 0.55 else "out"
            writer.writerow([day, sku, warehouse, kind, rng.randint(1, 50)])


if __name__ == "__main__":
    main()
