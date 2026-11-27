from collections.abc import Sequence


def first[T](items: Sequence[T]) -> T:
    """最初の要素を返す。"""
    return items[0]


skus = ["MD-1001", "MD-1002"]
counts = [33, 145]
reveal_type(first(skus))
reveal_type(first(counts))
first(skus).lower()
first(counts).lower()
