"""家計簿を CSV ファイルに読み書きする。"""

import csv
from pathlib import Path

from kakeibo.models import Entry, make_entry

FIELDS = ["day", "category", "amount", "memo"]


def load(path: Path) -> list[Entry]:
    """ファイルの記録をすべて読む。ファイルがなければ空のリストを返す。"""
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return [
            make_entry(row["day"], row["category"], row["amount"], row["memo"])
            for row in csv.DictReader(f)
        ]


def append(path: Path, entry: Entry) -> None:
    """記録を1件、ファイルの最後に書き足す。"""
    is_new = not path.exists()
    with path.open("a", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if is_new:
            writer.writeheader()
        writer.writerow(
            {
                "day": entry.day.isoformat(),
                "category": entry.category,
                "amount": entry.amount,
                "memo": entry.memo,
            }
        )
