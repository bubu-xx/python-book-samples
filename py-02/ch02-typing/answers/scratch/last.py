from collections.abc import Sequence


def last[T](items: Sequence[T]) -> T | None:
    """最後の要素を返す。空なら None。"""
    return items[-1] if items else None


reveal_type(last(["MD-1001", "MD-1002"]))
