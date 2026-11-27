import json
from collections.abc import Iterator, Mapping
from typing import Protocol


class Formatter(Protocol):
    def format(self, stock: Mapping[str, int]) -> Iterator[str]: ...


class JsonFormatter(Formatter):
    def format(self, stock: dict[str, int]) -> Iterator[str]:
        yield json.dumps(stock)


class CountFormatter(Formatter):
    def format(self, stock: Mapping[str, int], *, title: str) -> Iterator[str]:
        yield f"{title}: {len(stock)}"
