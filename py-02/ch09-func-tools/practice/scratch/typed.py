import functools
from collections.abc import Callable
from typing import Any


def loose(func: Callable[..., Any]) -> Callable[..., Any]:
    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        return func(*args, **kwargs)

    return wrapper


def keep[**P, R](func: Callable[P, R]) -> Callable[P, R]:
    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        return func(*args, **kwargs)

    return wrapper


@loose
def stock_a(sku: str) -> int:
    return 33


@keep
def stock_b(sku: str) -> int:
    return 33


reveal_type(stock_a)
reveal_type(stock_b)
stock_a(1001).upper()
stock_b(1001).upper()
