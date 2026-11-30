"""家計簿の1件の記録と、入力を記録に直す関数。"""

import re
from dataclasses import dataclass
from datetime import date

AMOUNT_PATTERN = re.compile(r"([1-9１-９]\d{0,2}(?:,\d{3})+|[1-9１-９]\d*)円?")
MONTH_PATTERN = re.compile(r"[0-9]{4}-(0[1-9]|1[0-2])")


class EntryError(ValueError):
    """記録の内容が正しくないときに送出する例外。"""


@dataclass(frozen=True)
class Entry:
    """家計簿の1件の記録。"""

    day: date
    category: str
    amount: int
    memo: str = ""


def parse_day(text: str) -> date:
    """「2026-11-01」の形の文字を日付に直す。"""
    try:
        return date.fromisoformat(text.strip())
    except ValueError as e:
        raise EntryError(
            f"日付が正しくありません（2026-11-01 の形で書きます）: {text!r}"
        ) from e


def parse_amount(text: str) -> int:
    """「1280」「1,280」「1280円」の形の文字を金額（円）に直す。"""
    match = AMOUNT_PATTERN.fullmatch(text.strip())
    if match is None:
        raise EntryError(f"金額の形が正しくありません: {text!r}")
    return int(match.group(1).replace(",", ""))


def make_entry(day: str, category: str, amount: str, memo: str = "") -> Entry:
    """入力の文字から記録を作る。正しくなければ EntryError を送出する。"""
    category = category.strip()
    if not category:
        raise EntryError("分類が空です")
    return Entry(parse_day(day), category, parse_amount(amount), memo.strip())


def parse_month(text: str) -> str:
    """「2026-11」の形の月を確かめて返す。正しくなければ EntryError を送出する。"""
    text = text.strip()
    if MONTH_PATTERN.fullmatch(text) is None:
        raise EntryError(f"月が正しくありません（2026-11 の形で書きます）: {text!r}")
    return text
