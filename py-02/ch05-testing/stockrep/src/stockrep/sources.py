"""入出庫の記録の出どころ。"""

import csv
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from stockrep.models import Movement


class MovementSource(Protocol):
    """入出庫の記録を出すもの。"""

    def movements(self) -> Iterable[Movement]: ...


@dataclass(frozen=True, slots=True)
class CsvSource:
    """CSV のファイルから記録を読む。"""

    path: Path

    def movements(self) -> Iterator[Movement]:
        with self.path.open(encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                yield Movement.from_row(row)
