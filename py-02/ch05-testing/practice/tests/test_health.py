import datetime as dt

from hypothesis import given
from hypothesis import strategies as st

from stockrep import Kind, Movement, totals


@given(st.integers(min_value=1, max_value=1000))
def test_new_sku_counts_alone(movements: list[Movement], quantity: int) -> None:
    movements.append(
        Movement(dt.date(2026, 11, 30), "MD-1003", "osaka", Kind.IN, quantity)
    )
    assert totals(movements)["MD-1003"] == quantity
