"""stockrep のコマンド。"""

import argparse
import datetime as dt
import logging
import sys
from collections.abc import Iterable, Iterator
from pathlib import Path

from stockrep.errors import StockrepError
from stockrep.formatters import FORMATTERS
from stockrep.inventory import Inventory, by_warehouse, up_to
from stockrep.models import WAREHOUSES
from stockrep.sources import ChainedSource, CsvSource, MovementSource
from stockrep.summary import daily_net
from stockrep.tools import atomic_write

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
    parser.add_argument(
        "--format", choices=sorted(FORMATTERS), default="text", help="報告の形"
    )
    parser.add_argument(
        "--json",
        dest="format",
        action="store_const",
        const="json",
        help="--format json と同じ",
    )
    parser.add_argument("--daily", action="store_true", help="日ごとの増減を出す")
    parser.add_argument(
        "--by-warehouse", action="store_true", help="倉庫ごとに分けて出す"
    )
    parser.add_argument(
        "--check", action="store_true", help="集計せずに、全部の行を確かめる"
    )
    parser.add_argument("-o", "--output", type=Path, help="結果をこのファイルに書く")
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
    lines = result_lines(args, ChainedSource(tuple(csv_sources)))
    write_lines(lines, args.output)


def result_lines(args: argparse.Namespace, source: MovementSource) -> Iterator[str]:
    """選んだ形の結果を、1行ずつ作る。"""
    until = args.until or today()
    if args.daily:
        for day, net in daily_net(up_to(source.movements(), until)):
            yield f"{day} {net:+6}"
    elif args.by_warehouse:
        for warehouse, inventory in by_warehouse(source.movements(), until).items():
            yield WAREHOUSES[warehouse]
            yield from FORMATTERS["text"].format(inventory, threshold=args.threshold)
    else:
        inventory = Inventory.from_movements(source.movements(), until)
        formatter = FORMATTERS[args.format]
        yield from formatter.format(inventory, until=until, threshold=args.threshold)


def write_lines(lines: Iterable[str], output: Path | None) -> None:
    """行を output に書く。output が None なら、標準出力に出す。"""
    if output is None:
        for line in lines:
            print(line)
        return
    with atomic_write(output) as f:
        for line in lines:
            print(line, file=f)
