from collections.abc import Iterator
from contextlib import contextmanager


@contextmanager
def logged(name: str) -> Iterator[None]:
    """name の処理の始めと、失敗したことを表示する。"""
    print(f"{name}: 始め")
    try:
        yield
    except ValueError as e:
        print(f"{name}: 失敗した（{e}）")


def total(rows: list[str]) -> int:
    with logged("集計"):
        return sum(int(r) for r in rows)


print(total(["40", "12"]))
print(total(["40", "十"]))
