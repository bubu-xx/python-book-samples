"""stockrep のコマンド。"""

import argparse
from pathlib import Path
lazy import json

from stockrep.sources import CsvSource
from stockrep.summary import report, totals


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stockrep", description="在庫の記録を集計します。"
    )
    parser.add_argument("csv", type=Path, help="入出庫の記録の CSV")
    parser.add_argument("--threshold", type=int, help="この数より少ない品番を知らせる")
    parser.add_argument("--json", action="store_true", help="JSON で出す")
    return parser


def main(argv: list[str] | None = None) -> None:
    args = build_parser().parse_args(argv)
    source = CsvSource(args.csv)
    if args.json:
        print(json.dumps(totals(source.movements()), ensure_ascii=False))
        return
    for line in report(source, args.threshold):
        print(line)
