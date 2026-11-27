import csv
import tracemalloc
from collections.abc import Callable
from pathlib import Path

from stockrep import CsvSource, totals


def make_csv(path: Path, rows: int) -> None:
    """rows 行の記録を書いた CSV を作る（品番は500種類）。"""
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["date", "sku", "warehouse", "kind", "quantity"])
        for i in range(rows):
            writer.writerow(["2026-11-02", f"MD-{1000 + i % 500}", "tokyo", "in", 3])


def stream(path: Path) -> None:
    totals(CsvSource(path).movements())


def load_all(path: Path) -> None:
    totals(list(CsvSource(path).movements()))


def peak_mb(work: Callable[[Path], None], path: Path) -> float:
    """work(path) を動かす間に、Python が確保したメモリの最大（MB）。"""
    tracemalloc.start()
    work(path)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1_000_000


for rows in (100_000, 200_000):
    path = Path(f"scratch/big-{rows}.csv")
    make_csv(path, rows)
    streamed = peak_mb(stream, path)
    listed = peak_mb(load_all, path)
    print(f"{rows:>7,} 行  流す: {streamed:5.2f} MB  リストにする: {listed:6.2f} MB")
