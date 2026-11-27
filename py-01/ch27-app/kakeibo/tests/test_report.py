from kakeibo.models import make_entry
from kakeibo.report import category_totals, format_report, in_month

ENTRIES = [
    make_entry("2026-11-03", "食費", "900"),
    make_entry("2026-10-31", "食費", "5000"),
    make_entry("2026-11-01", "食費", "1,280"),
    make_entry("2026-11-02", "交通", "420"),
    make_entry("2026-11-05", "日用品", "3,000"),
]


def test_in_month_sorted_by_day():
    days = [e.day.day for e in in_month(ENTRIES, "2026-11")]
    assert days == [1, 2, 3, 5]


def test_category_totals():
    picked = in_month(ENTRIES, "2026-11")
    assert category_totals(picked) == [("日用品", 3000), ("食費", 2180), ("交通", 420)]


def test_format_report():
    assert format_report(ENTRIES, "2026-11") == (
        "2026-11 の合計 5,600 円（4 件）\n"
        "     3,000 円  53.6%  日用品\n"
        "     2,180 円  38.9%  食費\n"
        "       420 円   7.5%  交通"
    )


def test_format_report_empty_month():
    assert format_report(ENTRIES, "2026-12") == "2026-12 の合計 0 円（0 件）"
