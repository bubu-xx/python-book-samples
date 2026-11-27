"""stockrep のコマンド。"""

import argparse
import datetime as dt
from pathlib import Path
lazy import json

from stockrep.sources import CsvSource
from stockrep.summary import report, totals


def today() -> dt.date:
    """今日の日付。テストで差し替えられるように、関数に分けておく。"""
    return dt.date.today()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stockrep", description="在庫の記録を集計します。"
    )
    parser.add_argument("csv", type=Path, help="入出庫の記録の CSV")
    parser.add_argument("--threshold", type=int, help="この数より少ない品番を知らせる")
    parser.add_argument(
        "--until",
        type=dt.date.fromisoformat,
        help="この日までの記録で数える（YYYY-MM-DD。既定は今日）",
    )
    parser.add_argument("--json", action="store_true", help="JSON で出す")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    source = CsvSource(args.csv)
    until = args.until or today()
    if args.json:
        print(json.dumps(totals(source.movements(), until), ensure_ascii=False))
        return
    for line in report(source, args.threshold, until):
        print(line)
