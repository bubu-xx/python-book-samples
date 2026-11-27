"""stockrep のコマンド。"""

import argparse
import asyncio
import datetime as dt
import logging
import sys
from collections.abc import Callable, Iterable, Iterator
from concurrent.futures import ProcessPoolExecutor
from contextlib import ExitStack
from pathlib import Path

lazy import httpx2
lazy import uvicorn

from stockrep._tools import atomic_write
from stockrep.errors import StockrepError
from stockrep.formatters import FORMATTERS, movement_csv_lines
from stockrep.inventory import Inventory, by_warehouse, up_to
from stockrep.models import WAREHOUSES
from stockrep.settings import Settings, load_settings
from stockrep.sources import ChainedSource, CsvSource, MovementSource
from stockrep.summary import daily_net
lazy from stockrep.api import AsyncWarehouseApi
lazy from stockrep.store import Keyed, MovementStore
lazy from stockrep.web import create_app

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
    check.add_argument(
        "-j", "--jobs", type=int, default=1, help="並べて確かめるプロセスの数"
    )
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
    serve = commands.add_parser(
        "serve", help="Web API を動かす（stockrep[web] が要る）"
    )
    serve.add_argument("--host", default="127.0.0.1", help="待ち受けるアドレス")
    serve.add_argument("--port", type=int, default=8000, help="待ち受けるポート")
    return parser


def _add_report_arguments(report: argparse.ArgumentParser) -> None:
    report.add_argument("csv_files", nargs="*", type=Path, help="入出庫の記録の CSV")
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
    report.add_argument(
        "--daily", action="store_true", help="日ごとの在庫の増減を、日付の順に出す"
    )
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
    if args.command == "check" and args.jobs < 1:
        parser.error("--jobs は1以上にしてください")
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
    """集計せずに、全部の行を確かめる。--jobs が2以上なら、ファイルごとにプロセスで並べる。"""
    if args.jobs == 1:
        count = sum(map(check_file, args.csv_files))
    else:
        with ProcessPoolExecutor(max_workers=args.jobs) as executor:
            count = sum(executor.map(check_file, args.csv_files))
    print(f"{count} 行とも正しい記録です")


def check_file(path: Path) -> int:
    """1つの CSV を確かめる。別のプロセスから呼べるように、モジュールの一番上に置く。"""
    return CsvSource(path).check()


def run_fetch(args: argparse.Namespace, settings: Settings) -> None:
    """倉庫の Web API から記録を取り込み、CSV の行で書き出すか、データベースに保存する。"""
    fetched = asyncio.run(fetch_all(settings, args.warehouses, args.since))
    if args.db:
        save_records(fetched, settings.database_path)
        return
    movements = (m for records in fetched.values() for _, m in records)
    write_lines(movement_csv_lines(movements), args.output)


def run_serve(args: argparse.Namespace, settings: Settings) -> None:
    """Web API を Uvicorn で動かす。Ctrl+C で止める。"""
    try:
        app = create_app(settings)
        serve = uvicorn.run
    except ModuleNotFoundError as e:
        msg = f"Web API には stockrep[web] が要ります（{e.name} がありません）"
        raise StockrepError(msg) from e
    serve(app, host=args.host, port=args.port)


async def fetch_all(
    settings: Settings, warehouses: list[str], since: dt.date | None
) -> dict[str, list[Keyed]]:
    """倉庫ごとの記録を、待ち時間を重ねて取ってくる。

    1つの倉庫でも失敗したら、残りの取り込みを取り消し、失敗をまとめた
    ExceptionGroup を送出する。
    """
    async with make_client(settings) as client:
        api = AsyncWarehouseApi(client, retries=settings.api_retries)
        try:
            async with asyncio.TaskGroup() as group:
                tasks = {
                    code: group.create_task(collect(api, code, since))
                    for code in warehouses
                }
        except* StockrepError as failed:
            msg = f"取り込めなかった倉庫が {len(failed.exceptions)} つあります"
            raise ExceptionGroup(msg, failed.exceptions) from None
    return {code: task.result() for code, task in tasks.items()}


async def collect(
    api: AsyncWarehouseApi, code: str, since: dt.date | None
) -> list[Keyed]:
    """1つの倉庫の記録を、id と記録の組のリストにする。"""
    return [(r.id, r.to_movement(code)) async for r in api.records(code, since)]


def save_records(fetched: dict[str, list[Keyed]], path: Path) -> None:
    """取り込んだ記録を、倉庫ごとにデータベースに保存する。"""
    with MovementStore(path) as store:
        for code, records in fetched.items():
            count = store.save(records)
            print(f"{WAREHOUSES[code]}: {count} 件を保存しました")


def make_client(settings: Settings) -> httpx2.AsyncClient:
    """倉庫の Web API につなぐクライアント。テストで差し替えられるように、関数に分けておく。

    トークンがあれば、Authorization ヘッダーで送る。トークンの中身を取り出すのは、ここだけ。
    """
    headers: dict[str, str] = {}
    if settings.api_token is not None:
        headers["Authorization"] = f"Bearer {settings.api_token.get_secret_value()}"
    return httpx2.AsyncClient(
        base_url=str(settings.api_url), timeout=settings.api_timeout, headers=headers
    )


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
    """行を output に書く。output が None なら、標準出力に出す。

    output に書けなければ（フォルダがない、権限がない、など）StockrepError。
    """
    if output is None:
        for line in lines:
            print(line)
        return
    try:
        with atomic_write(output) as f:
            for line in lines:
                print(line, file=f)
    except OSError as e:
        msg = f"ファイルに書けません: {output}（{e.strerror}）"
        raise StockrepError(msg) from e


COMMANDS: frozendict[str, Callable[[argparse.Namespace, Settings], None]] = frozendict(
    report=run_report, check=run_check, fetch=run_fetch, serve=run_serve
)
