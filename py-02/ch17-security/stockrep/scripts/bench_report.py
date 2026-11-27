"""report の集計（CSV を読んで、在庫を数える）にかかる時間を、同じ条件で繰り返し測る。

    uv run python scripts/bench_report.py 記録.csv [--repeat 回数]

経過時間（time.perf_counter）と CPU 時間（time.process_time）の、最短・中央値・最長を出す。
"""

import argparse
import datetime as dt
import statistics
import time
from pathlib import Path

from stockrep import ChainedSource, CsvSource, Inventory


def summary(label: str, seconds: list[float]) -> str:
    """測った秒数の、最短・中央値・最長を1行にする。"""
    return (
        f"{label}: 最短 {min(seconds):.3f} 秒、"
        f"中央値 {statistics.median(seconds):.3f} 秒、最長 {max(seconds):.3f} 秒"
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="集計にかかる時間を繰り返し測る")
    parser.add_argument("csv_file", type=Path, help="入出庫の記録の CSV")
    parser.add_argument("--repeat", type=int, default=5, help="測る回数")
    args = parser.parse_args()
    if args.repeat < 1:
        parser.error("--repeat は1以上にしてください")
    source = ChainedSource((CsvSource(args.csv_file),))
    walls: list[float] = []
    cpus: list[float] = []
    for _ in range(args.repeat):
        wall, cpu = time.perf_counter(), time.process_time()
        inventory = Inventory.from_movements(source.movements(), dt.date(2026, 12, 31))
        walls.append(time.perf_counter() - wall)
        cpus.append(time.process_time() - cpu)
    print(f"{len(inventory)} 品番を {args.repeat} 回数えました")
    print(summary("経過", walls))
    print(summary("CPU ", cpus))


if __name__ == "__main__":
    main()
