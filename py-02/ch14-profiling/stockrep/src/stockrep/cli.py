"""stockrep のコマンド。"""

import argparse
import datetime as dt
import logging
import sys
from collections.abc import Callable, Iterable, Iterator
from contextlib import ExitStack
from pathlib import Path

lazy import httpx2

from stockrep.errors import StockrepError
from stockrep.formatters import FORMATTERS, movement_csv_lines
from stockrep.inventory import Inventory, by_warehouse, up_to
from stockrep.models import WAREHOUSES
from stockrep.settings import Settings, load_settings
from stockrep.sources import ChainedSource, CsvSource, MovementSource
from stockrep.summary import daily_net
from stockrep.tools import atomic_write
lazy from stockrep.api import ApiSource, WarehouseApi
lazy from stockrep.store import MovementStore

logger = logging.getLogger(__name__)

DEFAULT_CONFIG = Path("stockrep.toml")


def today() -> dt.date:
    """今日の日付。テストで差し替えられるように、関数に分けておく。"""
    return dt.date.today()


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="stockrep", description="在庫の記録を集計します。"
    )
    parser.add_argument(
        "-v", "--verbose", action="count", default=0, help="記録を詳しく出す"
    )
    parser.add_argument(
        "--config", type=Path, help="設定のファイル（既定は ./stockrep.toml）"
    )
    commands = parser.add_subparsers(dest="command", required=True)
    report = commands.add_parser("report", help="在庫を集計して報告する")
    _add_report_arguments(report)
    check = commands.add_parser("check", help="集計せずに、全部の行を確かめる")
    check.add_argument("csv_files", nargs="+", type=Path, help="入出庫の記録の CSV")
    fetch = commands.add_parser("fetch", help="倉庫の Web API から記録を取り込む")
    fetch.add_argument(
        "warehouses", nargs="+", choices=sorted(WAREHOUSES), help="倉庫のコード"
    )
    fetch.add_argument(
        "--since", type=dt.date.fromisoformat, help="この日からの記録（YYYY-MM-DD）"
    )
    where = fetch.add_mutually_exclusive_group()
    where.add_argument("-o", "--output", type=Path, help="CSV をこのファイルに書く")
    where.add_argument("--db", action="store_true", help="データベースに保存する")
    return parser


def _add_report_arguments(report: argparse.ArgumentParser) -> None:
    report.add_argument(
        "csv_files", nargs="*", type=Path, help="入出庫の記録の CSV（日付の順に並べる）"
    )
    report.add_argument(
        "--db", action="store_true", help="データベースの記録を、CSV の後ろにつなぐ"
    )
    report.add_argument("--threshold", type=int, help="この数より少ない品番を知らせる")
    report.add_argument(
        "--until",
        type=dt.date.fromisoformat,
        help="この日までの記録で数える（YYYY-MM-DD。既定は今日）",
    )
    report.add_argument(
        "--format", choices=sorted(FORMATTERS), default="text", help="報告の形"
    )
    report.add_argument(
        "--json",
        dest="format",
        action="store_const",
        const="json",
        help="--format json と同じ",
    )
    report.add_argument("--daily", action="store_true", help="日ごとの増減を出す")
    report.add_argument(
        "--by-warehouse", action="store_true", help="倉庫ごとに分けて出す"
    )
    report.add_argument("-o", "--output", type=Path, help="結果をこのファイルに書く")


def setup_logging(verbose: int) -> None:
    """-v の数で、記録を出すレベルを決める（なし: WARNING、-v: INFO、-vv: DEBUG）。"""
    level = [logging.WARNING, logging.INFO, logging.DEBUG][min(verbose, 2)]
    logging.basicConfig(level=level, format="%(levelname)s %(name)s: %(message)s")


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    """引数を読む。add_argument() では書けない決まりも、ここで確かめる。"""
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "report" and not args.csv_files and not args.db:
        parser.error("report には、CSV のファイルか --db が要ります")
    return args


def main(argv: list[str] | None = None) -> int:
    """コマンドの入口。失敗を知らせに直し、終了コードを返す。"""
    args = parse_args(argv)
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
    """コマンドの本体。設定を読んでから、サブコマンドの関数を表から選んで呼ぶ。"""
    config = args.config
    if config is None and DEFAULT_CONFIG.is_file():
        config = DEFAULT_CONFIG
    settings = load_settings(config)
    COMMANDS[args.command](args, settings)


def run_report(args: argparse.Namespace, settings: Settings) -> None:
    """在庫を集計して報告する。--db なら、データベースの記録を CSV の後ろにつなぐ。"""
    with ExitStack() as stack:
        sources: list[MovementSource] = [CsvSource(path) for path in args.csv_files]
        if args.db:
            store = MovementStore(settings.database_path, create=False)
            sources.append(stack.enter_context(store))
        write_lines(result_lines(args, ChainedSource(tuple(sources))), args.output)


def run_check(args: argparse.Namespace, settings: Settings) -> None:
    """集計せずに、全部の行を確かめる。"""
    count = sum(CsvSource(path).check() for path in args.csv_files)
    print(f"{count} 行とも正しい記録です")


def run_fetch(args: argparse.Namespace, settings: Settings) -> None:
    """倉庫の Web API から記録を取り込み、CSV の行で書き出すか、データベースに保存する。"""
    with make_client(settings) as client:
        api = WarehouseApi(client, retries=settings.api_retries)
        if args.db:
            save_records(api, args.warehouses, args.since, settings.database_path)
            return
        sources = tuple(ApiSource(api, code, args.since) for code in args.warehouses)
        write_lines(movement_csv_lines(ChainedSource(sources).movements()), args.output)


def save_records(
    api: WarehouseApi, warehouses: list[str], since: dt.date | None, path: Path
) -> None:
    """倉庫ごとに記録を取り込み、データベースに保存する。"""
    with MovementStore(path) as store:
        for code in warehouses:
            records = ((r.id, r.to_movement(code)) for r in api.records(code, since))
            count = store.save(records)
            print(f"{WAREHOUSES[code]}: {count} 件を保存しました")


def make_client(settings: Settings) -> httpx2.Client:
    """倉庫の Web API につなぐクライアント。テストで差し替えられるように、関数に分けておく。"""
    return httpx2.Client(base_url=str(settings.api_url), timeout=settings.api_timeout)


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


COMMANDS: frozendict[str, Callable[[argparse.Namespace, Settings], None]] = frozendict(
    report=run_report, check=run_check, fetch=run_fetch
)
