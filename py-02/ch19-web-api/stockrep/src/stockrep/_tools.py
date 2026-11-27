"""stockrep の中で使う、関数に処理を足す道具。"""

import asyncio
import functools
import logging
import time
from collections.abc import Awaitable, Callable, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import TextIO

logger = logging.getLogger(__name__)


def retry[**P, R](
    *,
    on: tuple[type[Exception], ...],
    attempts: int = 3,
    wait: float = 0.5,
    sleep: Callable[[float], None] = time.sleep,
) -> Callable[[Callable[P, R]], Callable[P, R]]:
    """on の例外が送出されたら、待つ時間を倍にしながら、合わせて attempts 回まで呼ぶ。

    最後の1回も失敗したら、その例外をそのまま送出する。何度呼んでも結果が
    変わらない処理にだけ付ける。
    """
    _check_attempts(attempts)

    def decorate(func: Callable[P, R]) -> Callable[P, R]:
        @functools.wraps(func)
        def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, attempts):
                try:
                    return func(*args, **kwargs)
                except on as e:
                    delay = wait * 2 ** (attempt - 1)
                    _warn_retry(func, attempt, attempts, delay, e)
                    sleep(delay)
            return func(*args, **kwargs)

        return wrapper

    return decorate


def aretry[**P, R](
    *,
    on: tuple[type[Exception], ...],
    attempts: int = 3,
    wait: float = 0.5,
    sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
) -> Callable[[Callable[P, Awaitable[R]]], Callable[P, Awaitable[R]]]:
    """retry の async の関数版。待つ間は、他のタスクに順番を譲る。"""
    _check_attempts(attempts)

    def decorate(func: Callable[P, Awaitable[R]]) -> Callable[P, Awaitable[R]]:
        @functools.wraps(func)
        async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
            for attempt in range(1, attempts):
                try:
                    return await func(*args, **kwargs)
                except on as e:
                    delay = wait * 2 ** (attempt - 1)
                    _warn_retry(func, attempt, attempts, delay, e)
                    await sleep(delay)
            return await func(*args, **kwargs)

        return wrapper

    return decorate


def _check_attempts(attempts: int) -> None:
    """attempts が1より小さければ、ValueError を送出する。"""
    if attempts < 1:
        msg = f"attempts は1以上にしてください: {attempts}"
        raise ValueError(msg)


def _warn_retry(
    func: Callable[..., object], attempt: int, attempts: int, delay: float, e: Exception
) -> None:
    """呼び直すことを、WARNING で記録する。"""
    logger.warning(
        "%s が失敗しました（%d/%d 回目）。%.1f 秒後に呼び直します: %s",
        func.__qualname__,
        attempt,
        attempts,
        delay,
        e,
    )


@contextmanager
def atomic_write(path: Path, encoding: str = "utf-8") -> Iterator[TextIO]:
    """path に書く。with の中が最後まで進んだときだけ、path を置き換える。

    途中で例外が送出されたら、path は元のまま残し、一時ファイルを消す。
    同じ path に同時に書くのは、1つのプロセスだけとする。
    """
    tmp = path.with_name(f".{path.name}.tmp")
    try:
        with tmp.open("w", encoding=encoding) as f:
            yield f
        tmp.replace(path)
    finally:
        tmp.unlink(missing_ok=True)
