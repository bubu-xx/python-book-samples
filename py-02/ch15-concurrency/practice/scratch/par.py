"""check と同じ確かめを、2つのファイルについて、4つのやり方で動かして比べる。"""

import sys
import time
from concurrent.futures import (
    Executor,
    InterpreterPoolExecutor,
    ProcessPoolExecutor,
    ThreadPoolExecutor,
)
from pathlib import Path

from stockrep import CsvSource

PATHS = [Path("scratch/big.csv"), Path("scratch/big2.csv")]
KINDS = [None, ThreadPoolExecutor, ProcessPoolExecutor, InterpreterPoolExecutor]


def check_file(path: Path) -> int:
    return CsvSource(path).check()


def timed(kind: type[Executor] | None) -> float:
    """kind で（None なら1つずつ順に）全部のファイルを確かめ、経過時間を返す。"""
    start = time.perf_counter()
    if kind is None:
        count = sum(map(check_file, PATHS))
    else:
        with kind(max_workers=2) as executor:
            count = sum(executor.map(check_file, PATHS))
    assert count == 1_000_000
    return time.perf_counter() - start


if __name__ == "__main__":
    print("GIL:", "あり" if sys._is_gil_enabled() else "なし")
    for kind in KINDS:
        seconds = min(timed(kind) for _ in range(3))
        print(f"{seconds:.2f} 秒  {kind.__name__ if kind else '順に'}")
