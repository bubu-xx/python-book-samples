from collections.abc import Sequence
from typing import Any


def first_object(items: Sequence[object]) -> object:
    return items[0]


def first_any(items: Sequence[Any]) -> Any:
    return items[0]


skus = ["MD-1001", "MD-1002"]
first_object(skus).lower()
first_any(skus).lower()
first_any([33, 145]).lower()
