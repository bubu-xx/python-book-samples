import asyncio
from collections.abc import Callable
from pathlib import Path

import pytest

from stockrep._tools import aretry, atomic_write, retry


def make_flaky(failures: int) -> Callable[[], str]:
    """failures 回だけ ConnectionError を送出してから、成功する関数を作る。"""
    calls = 0

    def fetch() -> str:
        nonlocal calls
        calls += 1
        if calls <= failures:
            msg = f"{calls} 回目は失敗"
            raise ConnectionError(msg)
        return "ok"

    return fetch


def test_retry_until_success(caplog: pytest.LogCaptureFixture) -> None:
    waits: list[float] = []
    call = retry(on=(ConnectionError,), sleep=waits.append)(make_flaky(2))
    assert call() == "ok"
    assert waits == [0.5, 1.0]
    assert [(r.name, r.levelname) for r in caplog.records] == [
        ("stockrep._tools", "WARNING"),
        ("stockrep._tools", "WARNING"),
    ]


def test_retry_gives_up_with_last_error() -> None:
    waits: list[float] = []
    call = retry(on=(ConnectionError,), sleep=waits.append)(make_flaky(3))
    with pytest.raises(ConnectionError, match="^3 回目は失敗$"):
        call()
    assert waits == [0.5, 1.0]


def test_retry_does_not_retry_other_errors() -> None:
    waits: list[float] = []

    @retry(on=(ConnectionError,), sleep=waits.append)
    def broken() -> str:
        raise KeyError("sku")

    with pytest.raises(KeyError):
        broken()
    assert waits == []


def test_retry_rejects_zero_attempts() -> None:
    with pytest.raises(ValueError, match="attempts は1以上"):
        retry(on=(ConnectionError,), attempts=0)


def test_retry_keeps_name_and_doc() -> None:
    @retry(on=(ConnectionError,))
    def fetch_stock() -> str:
        """倉庫の在庫を取ってくる。"""
        return "ok"

    assert fetch_stock.__name__ == "fetch_stock"
    assert fetch_stock.__doc__ == "倉庫の在庫を取ってくる。"


def test_aretry_until_success() -> None:
    waits: list[float] = []

    async def record(seconds: float) -> None:
        waits.append(seconds)

    flaky = make_flaky(2)

    @aretry(on=(ConnectionError,), sleep=record)
    async def fetch() -> str:
        return flaky()

    assert asyncio.run(fetch()) == "ok"
    assert waits == [0.5, 1.0]


def test_aretry_rejects_zero_attempts() -> None:
    with pytest.raises(ValueError, match="attempts は1以上"):
        aretry(on=(ConnectionError,), attempts=0)


def test_atomic_write_replaces_when_done(tmp_path: Path) -> None:
    out = tmp_path / "report.txt"
    out.write_text("前回の報告\n", encoding="utf-8")
    with atomic_write(out) as f:
        f.write("今回の報告\n")
    assert out.read_text(encoding="utf-8") == "今回の報告\n"
    assert [p.name for p in tmp_path.iterdir()] == ["report.txt"]


def test_atomic_write_keeps_old_file_on_error(tmp_path: Path) -> None:
    out = tmp_path / "report.txt"
    out.write_text("前回の報告\n", encoding="utf-8")
    with pytest.raises(RuntimeError), atomic_write(out) as f:
        f.write("書きかけ")
        raise RuntimeError("途中で失敗")
    assert out.read_text(encoding="utf-8") == "前回の報告\n"
    assert [p.name for p in tmp_path.iterdir()] == ["report.txt"]
