"""入出庫の記録の出どころ。"""

import csv
import logging
from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from stockrep.errors import InvalidRecordError, SourceError
from stockrep.models import Movement

logger = logging.getLogger(__name__)


class MovementSource(Protocol):
    """入出庫の記録を出すもの。"""

    def movements(self) -> Iterable[Movement]: ...


@dataclass(frozen=True, slots=True)
class CsvSource:
    """CSV のファイルから記録を読む。"""

    path: Path

    def movements(self) -> Iterator[Movement]:
        """記録を順に出す。正しくない行があれば InvalidRecordError を送出する。

        ファイルは、最初の記録を取り出すときに開き、最後まで読むと閉じる。
        途中でやめるときは、返したジェネレータの close() を呼ぶ（contextlib の
        closing() で囲む）と、その場で閉じる。
        """
        for line, row in self._rows():
            yield _parse(line, row)

    def check(self) -> int:
        """全部の行を確かめ、正しい行の数を返す。

        正しくない行があれば、行ごとの InvalidRecordError をまとめた
        ExceptionGroup を送出する。
        """
        errors: list[InvalidRecordError] = []
        count = 0
        for line, row in self._rows():
            try:
                _parse(line, row)
            except InvalidRecordError as e:
                errors.append(e)
            else:
                count += 1
        if errors:
            msg = f"{self.path} に正しくない行が {len(errors)} 件あります"
            raise ExceptionGroup(msg, errors)
        return count

    def _rows(self) -> Iterator[tuple[int, dict[str, str]]]:
        """行の番号と、列の名前から値を引く辞書の組を、順に出す。"""
        logger.debug("読み始めます: %s", self.path)
        count = 0
        try:
            with self.path.open(encoding="utf-8-sig", newline="") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    count += 1
                    yield reader.line_num, row
        except OSError as e:
            msg = f"記録を読めません: {self.path}（{e.strerror}）"
            raise SourceError(msg) from e
        logger.info("%s を読み終えました（%d 行）", self.path, count)


@dataclass(frozen=True, slots=True)
class ChainedSource:
    """いくつもの出どころを、渡した順に1本の流れにつなぐ。"""

    sources: tuple[MovementSource, ...]

    def movements(self) -> Iterator[Movement]:
        """記録を、出どころを渡した順に出す。次の出どころは、前を読み終えてから読む。"""
        return (*s.movements() for s in self.sources)


def _parse(line: int, row: dict[str, str]) -> Movement:
    """1行を記録にする。正しくなければ、行の番号をつけた例外に置き換える。"""
    if None in row.values():
        raise InvalidRecordError(line, "列が足りません")
    try:
        return Movement.from_row(row)
    except KeyError as e:
        raise InvalidRecordError(line, f"列がありません: {e.args[0]}") from e
    except ValueError as e:
        raise InvalidRecordError(line, str(e)) from e
