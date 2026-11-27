from warikan.core import split_bill


def test_tuple_assert():
    assert (split_bill(10000, 3) == 3333, "切り上げていない")
