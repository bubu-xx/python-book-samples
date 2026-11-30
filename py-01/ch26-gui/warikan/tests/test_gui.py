import pytest

from warikan.gui import make_message


def test_make_message():
    assert make_message("10000", "3", "1") == "1人 3,334 円（おつり 2 円）"


def test_make_message_accepts_spaces():
    assert make_message(" 10000 ", "3", "100") == "1人 3,400 円（おつり 200 円）"


@pytest.mark.parametrize(
    ("total", "people", "unit", "words"),
    [
        ("", "3", "1", "合計金額には整数"),
        ("10000", "三", "1", "人数には整数"),
        ("10000", "3", "1.5", "集める単位には整数"),
        ("10000", "0", "1", "人数は1以上"),
        ("10000", "3", "0", "集める単位は1以上"),
    ],
)
def test_make_message_errors(total, people, unit, words):
    with pytest.raises(ValueError, match=words):
        make_message(total, people, unit)
