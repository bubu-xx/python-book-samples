from datetime import date

import pytest

from kakeibo.models import Entry, EntryError, make_entry, parse_amount, parse_month


@pytest.mark.parametrize(
    ("text", "expected"),
    [("1280", 1280), ("1,280", 1280), ("1280円", 1280), ("1,234,567円", 1234567)],
)
def test_parse_amount(text, expected):
    assert parse_amount(text) == expected


@pytest.mark.parametrize("text", ["", "12,80", "-500", "千円", "1280ドル"])
def test_parse_amount_rejects(text):
    with pytest.raises(EntryError, match="金額"):
        parse_amount(text)


def test_make_entry():
    entry = make_entry("2026-11-01", " 食費 ", "1,280円", "スーパー")
    assert entry == Entry(date(2026, 11, 1), "食費", 1280, "スーパー")


def test_make_entry_rejects_bad_day():
    with pytest.raises(EntryError, match="日付"):
        make_entry("2026/11/01", "食費", "1280")


def test_make_entry_rejects_empty_category():
    with pytest.raises(EntryError, match="分類"):
        make_entry("2026-11-01", "  ", "1280")


@pytest.mark.parametrize("text", ["2026/11", "11", "2026-1", "2026-13"])
def test_parse_month_rejects(text):
    with pytest.raises(EntryError, match="月"):
        parse_month(text)
