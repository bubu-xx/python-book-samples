"""家計簿のコマンド。"""

import argparse
from pathlib import Path

from kakeibo import report, storage
from kakeibo.models import EntryError, make_entry, parse_month


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="kakeibo", description="小さな家計簿です。")
    parser.add_argument(
        "--file", type=Path, default=Path("kakeibo.csv"), help="記録のファイル"
    )
    sub = parser.add_subparsers(dest="command", required=True)

    add = sub.add_parser("add", help="1件記録する")
    add.add_argument("day", help="日付（2026-11-01 の形）")
    add.add_argument("category", help="分類（食費など）")
    add.add_argument("amount", help="金額（1280、1,280、1280円）")
    add.add_argument("--memo", default="", help="メモ")

    show = sub.add_parser("list", help="記録を一覧にする")
    show.add_argument("--month", help="月で絞る（2026-11 の形）")

    rep = sub.add_parser("report", help="月の集計を出す")
    rep.add_argument("month", help="月（2026-11 の形）")
    return parser


def main(argv: list[str] | None = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "add":
            entry = make_entry(args.day, args.category, args.amount, args.memo)
            storage.append(args.file, entry)
            print(f"記録しました: {entry.day} {entry.category} {entry.amount:,} 円")
        elif args.command == "list":
            entries = storage.load(args.file)
            if args.month:
                entries = report.in_month(entries, parse_month(args.month))
            for e in sorted(entries, key=lambda e: e.day):
                print(f"{e.day}{e.amount:>8,} 円  {e.category}  {e.memo}".rstrip())
        elif args.command == "report":
            month = parse_month(args.month)
            print(report.format_report(storage.load(args.file), month))
    except EntryError as e:
        parser.error(str(e))
