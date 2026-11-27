"""stockrep のコマンド。"""

import argparse
import datetime as dt
import logging
import sys
from pathlib import Path
lazy import json

from stockrep.errors import StockrepError
from stockrep.sources import ChainedSource, CsvSource
from stockrep.summary import daily_net, report, totals

logger = logging.getLogger(__name__)


def today() -> dt.date:
    """今日の日付。テストで差し替えられるように、関数に分けておく。"""
    return dt.date.today()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stockrep", description="在庫の記録を集計します。"
    )
    parser.add_argument(
        "csv_files", nargs="+", type=Path, help="入出庫の記録の CSV（日付の順に並べる）"
    )
    parser.add_argument(
        "-v", "--verbose", action="count", default=0, help="記録を詳しく出す"
    )
    parser.add_argument("--threshold", type=int, help="この数より少ない品番を知らせる")
    parser.add_argument(
        "--until",
        type=dt.date.fromisoformat,
        help="この日までの記録で数える（YYYY-MM-DD。既定は今日）",
    )
    parser.add_argument("--json", action="store_true", help="JSON で出す")
    parser.add_argument("--daily", action="store_true", help="日ごとの増減を出す")
    parser.add_argument(
        "--check", action="store_true", help="集計せずに、全部の行を確かめる"
    )
    return parser


def setup_logging(verbose: int) -> None:
    """-v の数で、記録を出すレベルを決める（なし: WARNING、-v: INFO、-vv: DEBUG）。"""
    level = [logging.WARNING, logging.INFO, logging.DEBUG][min(verbose, 2)]
    logging.basicConfig(level=level, format="%(levelname)s %(name)s: %(message)s")


def main(argv: list[str] | None = None) -> int:
    """コマンドの入口。失敗を知らせに直し、終了コードを返す。"""
    args = build_parser().parse_args(argv)
    setup_logging(args.verbose)
    status = 0
    try:
        run(args)
    except* StockrepError as group:
        for e in group.exceptions:
            logger.debug("止まった理由", exc_info=e)
            print(f"stockrep: {e}", file=sys.stderr)
        if group.message:
            print(f"stockrep: {group.message}", file=sys.stderr)
        status = 1
    return status


def run(args: argparse.Namespace) -> None:
    """コマンドの本体。"""
    csv_sources = [CsvSource(path) for path in args.csv_files]
    if args.check:
        count = sum(s.check() for s in csv_sources)
        print(f"{count} 行とも正しい記録です")
        return
    source = ChainedSource(tuple(csv_sources))
    until = args.until or today()
    if args.daily:
        movements = (m for m in source.movements() if m.date <= until)
        for day, net in daily_net(movements):
            print(f"{day} {net:+6}")
        return
    if args.json:
        print(json.dumps(totals(source.movements(), until), ensure_ascii=False))
        return
    for line in report(source, args.threshold, until):
        print(line)
