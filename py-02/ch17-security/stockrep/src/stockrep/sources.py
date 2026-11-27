"""入出庫の記録の出どころ。"""

import csv
import logging
import operator
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

from stockrep.errors import InvalidRecordError, SourceError
from stockrep.models import COLUMNS, Movement

logger = logging.getLogger(__name__)

# 記録に要る列の値を、COLUMNS の順に並べた組
type Fields = tuple[str, ...]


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
        for line, fields in self._rows():
            yield _parse(line, fields)

    def check(self) -> int:
        """全部の行を確かめ、正しい行の数を返す。

        正しくない行があれば、行ごとの InvalidRecordError をまとめた
        ExceptionGroup を送出する。列の名前の行に足りない列があれば、
        その InvalidRecordError をそのまま送出する。
        """
        errors: list[InvalidRecordError] = []
        count = 0
        for line, fields in self._rows():
            try:
                _parse(line, fields)
            except InvalidRecordError as e:
                errors.append(e)
            else:
                count += 1
        if errors:
            msg = f"{self.path} に正しくない行が {len(errors)} 件あります"
            raise ExceptionGroup(msg, errors)
        return count

    def _rows(self) -> Iterator[tuple[int, Fields | None]]:
        """行の番号と、記録に要る列の値の組を、順に出す。

        列の名前の行に足りない列があれば、1行目の InvalidRecordError を送出する。
        列の名前の行より値の少ない行は、値の代わりに None を出す。空の行は飛ばす。
        """
        logger.debug("読み始めます: %s", self.path)
        count = 0
        try:
            with self.path.open(encoding="utf-8-sig", newline="") as f:
                reader = csv.reader(f)
                header = next(reader, [])
                pick = _column_picker(header)
                for row in reader:
                    if not row:
                        continue
                    count += 1
                    fields = pick(row) if len(row) >= len(header) else None
                    yield reader.line_num, fields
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


def _column_picker(header: list[str]) -> Callable[[list[str]], Fields]:
    """列の名前の行から、1行の値のリストから記録に要る列を取り出す関数を作る。"""
    position = {name: i for i, name in enumerate(header)}
    for name in COLUMNS:
        if name not in position:
            raise InvalidRecordError(1, f"列がありません: {name}")
    return operator.itemgetter(*(position[name] for name in COLUMNS))


def _parse(line: int, fields: Fields | None) -> Movement:
    """1行を記録にする。正しくなければ、行の番号をつけた例外に置き換える。"""
    if fields is None:
        raise InvalidRecordError(line, "列が足りません")
    try:
        return Movement.from_fields(*fields)
    except ValueError as e:
        raise InvalidRecordError(line, str(e)) from e
