from collections.abc import Sequence


def average(values: list[float]) -> float:
    return sum(values) / len(values)


def average_seq(values: Sequence[float]) -> float:
    return sum(values) / len(values)


counts: list[int] = [12, 35, 8]
average(counts)
average_seq(counts)
