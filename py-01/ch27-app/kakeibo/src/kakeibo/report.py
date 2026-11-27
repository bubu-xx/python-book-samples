"""家計簿の集計。"""

from collections import Counter

from kakeibo.models import Entry


def in_month(entries: list[Entry], month: str) -> list[Entry]:
    """「2026-11」のような月に入る記録を、日付の順に返す。"""
    picked = [e for e in entries if e.day.strftime("%Y-%m") == month]
    return sorted(picked, key=lambda e: e.day)


def category_totals(entries: list[Entry]) -> list[tuple[str, int]]:
    """分類ごとの合計を、多い順に返す。"""
    totals: Counter[str] = Counter()
    for e in entries:
        totals[e.category] += e.amount
    return totals.most_common()


def format_report(entries: list[Entry], month: str) -> str:
    """月の報告の文を作る。"""
    picked = in_month(entries, month)
    total = sum(e.amount for e in picked)
    lines = [f"{month} の合計 {total:,} 円（{len(picked)} 件）"]
    for category, amount in category_totals(picked):
        share = amount / total * 100
        lines.append(f"{amount:>10,} 円 {share:5.1f}%  {category}")
    return "\n".join(lines)
