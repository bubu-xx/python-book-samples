"""入出庫の記録を、SQLite のデータベースに保存する。"""

import datetime as dt
import sqlite3
from collections.abc import Iterable, Iterator
from contextlib import contextmanager
from itertools import batched
from pathlib import Path
from types import TracebackType
from typing import Self

from stockrep.errors import DuplicateMovementError, StoreError
from stockrep.models import Kind, Movement

SCHEMA = """
CREATE TABLE IF NOT EXISTS movements (
    id        TEXT PRIMARY KEY,
    date      TEXT NOT NULL,
    sku       TEXT NOT NULL,
    warehouse TEXT NOT NULL,
    kind      TEXT NOT NULL CHECK (kind IN ('in', 'out')),
    quantity  INTEGER NOT NULL CHECK (quantity > 0)
) STRICT
"""

UPSERT = """
INSERT INTO movements (id, date, sku, warehouse, kind, quantity)
VALUES (?, ?, ?, ?, ?, ?)
ON CONFLICT (id) DO UPDATE SET
    date = excluded.date,
    sku = excluded.sku,
    warehouse = excluded.warehouse,
    kind = excluded.kind,
    quantity = excluded.quantity
"""

SELECT = """
SELECT date, sku, warehouse, kind, quantity FROM movements ORDER BY date, id
"""

INSERT = """
INSERT INTO movements (id, date, sku, warehouse, kind, quantity)
VALUES (?, ?, ?, ?, ?, ?)
"""

SELECT_ONE = """
SELECT date, sku, warehouse, kind, quantity FROM movements WHERE id = ?
"""

# 一覧の1ページ目と、id が after の記録より後（日付の順、同じ日は id の順）のページ
PAGE_FIRST = """
SELECT id, date, sku, warehouse, kind, quantity FROM movements
ORDER BY date, id LIMIT ?
"""

PAGE_AFTER = """
SELECT id, date, sku, warehouse, kind, quantity FROM movements
WHERE (date, id) > (SELECT date, id FROM movements WHERE id = ?)
ORDER BY date, id LIMIT ?
"""

# 記録の id と記録の組。同じ id の記録は、データベースに1件だけ入る。
type Keyed = tuple[str, Movement]


class MovementStore:
    """入出庫の記録を保存するデータベース。MovementSource としても使える。

    作ったときに開き、close() を呼ぶか with を抜けたときに閉じる。
    作ったスレッドの中だけで使う（他のスレッドから読み書きすると StoreError）。
    """

    def __init__(self, path: Path, *, create: bool = True) -> None:
        if not create and not path.is_file():
            msg = f"データベースがありません: {path}"
            raise StoreError(msg)
        self.path = path
        with self._errors("を開けません"):
            self._conn = _connect(path)

    def __enter__(self) -> Self:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()

    def close(self) -> None:
        """データベースを閉じる。確定していない変更は取り消される。"""
        self._conn.close()

    def save(self, records: Iterable[Keyed], *, batch_size: int = 500) -> int:
        """記録を batch_size 件ずつ確定しながら保存し、保存した件数を返す。

        同じ id の記録がすでにあれば、新しい値で上書きする。途中で失敗したら、
        それまでに確定した組は残り、失敗した組は1件も残らない。
        """
        count = 0
        for batch in batched(records, batch_size):
            rows = [_to_row(record_id, m) for record_id, m in batch]
            with self._errors("に書き込めません"), self._conn:
                self._conn.executemany(UPSERT, rows)
            count += len(rows)
        return count

    def movements(self) -> Iterator[Movement]:
        """保存した記録を、日付の順（同じ日は id の順）に出す。"""
        with self._errors("を読めません"):
            for row in self._conn.execute(SELECT):
                yield _from_row(*row)

    def add(self, record_id: str, movement: Movement) -> None:
        """記録を1件足す。同じ id の記録がすでにあれば DuplicateMovementError。"""
        with self._errors("に書き込めません"), self._conn:
            try:
                self._conn.execute(INSERT, _to_row(record_id, movement))
            except sqlite3.IntegrityError as e:
                if e.sqlite_errorname != "SQLITE_CONSTRAINT_PRIMARYKEY":
                    raise
                msg = f"同じ id の記録があります: {record_id}"
                raise DuplicateMovementError(msg) from e

    def get(self, record_id: str) -> Movement | None:
        """id の記録を返す。なければ None。"""
        with self._errors("を読めません"):
            row = self._conn.execute(SELECT_ONE, (record_id,)).fetchone()
        return None if row is None else _from_row(*row)

    def page(self, *, after: str | None = None, limit: int) -> list[Keyed]:
        """日付の順（同じ日は id の順）に、id が after の記録の次から limit 件を返す。

        after が None なら、最初から返す。after の id の記録がなければ ValueError。
        """
        if after is not None and self.get(after) is None:
            msg = f"記録がありません: {after}"
            raise ValueError(msg)
        with self._errors("を読めません"):
            if after is None:
                rows = self._conn.execute(PAGE_FIRST, (limit,)).fetchall()
            else:
                rows = self._conn.execute(PAGE_AFTER, (after, limit)).fetchall()
        return [(record_id, _from_row(*rest)) for record_id, *rest in rows]

    @contextmanager
    def _errors(self, failed: str) -> Iterator[None]:
        """sqlite3 の例外を、何ができなかったかを書いた StoreError に置き換える。"""
        try:
            yield
        except sqlite3.Error as e:
            msg = f"データベース{failed}: {self.path}（{e}）"
            raise StoreError(msg) from e


def _connect(path: Path) -> sqlite3.Connection:
    """path のデータベースにつなぎ、表がなければ作る。失敗したら、つないだ接続を閉じる。"""
    conn = sqlite3.connect(path, autocommit=False)
    try:
        with conn:
            conn.execute(SCHEMA)
    except sqlite3.Error:
        conn.close()
        raise
    return conn


def _from_row(
    date: str, sku: str, warehouse: str, kind: str, quantity: int
) -> Movement:
    """表の1行の値を、記録にする。"""
    return Movement(dt.date.fromisoformat(date), sku, warehouse, Kind(kind), quantity)


def _to_row(record_id: str, m: Movement) -> tuple[str, str, str, str, str, int]:
    """記録を、表の1行の値にする。日付は ISO 8601 の文字列にする。"""
    return (record_id, m.date.isoformat(), m.sku, m.warehouse, m.kind.value, m.quantity)
