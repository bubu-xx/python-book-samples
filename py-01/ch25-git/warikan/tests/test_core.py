import pytest

from warikan.core import change, split_bill


@pytest.mark.parametrize(
    ("total", "people", "unit", "expected"),
    [
        (10000, 3, 1, 3334),
        (9000, 3, 1, 3000),
        (1, 3, 1, 1),
        (10000, 3, 100, 3400),
        (10000, 4, 500, 2500),
    ],
)
def test_split_bill(total, people, unit, expected):
    assert split_bill(total, people, unit) == expected


@pytest.mark.parametrize(
    ("total", "people", "unit", "expected"),
    [
        (9000, 3, 1, 0),
        (10000, 3, 1, 2),
        (10000, 3, 100, 200),
    ],
)
def test_change(total, people, unit, expected):
    assert change(total, people, unit) == expected


def test_split_bill_rejects_zero_people():
    with pytest.raises(ValueError, match="人数"):
        split_bill(10000, 0)
