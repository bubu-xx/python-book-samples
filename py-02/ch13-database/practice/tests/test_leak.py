import sqlite3
from pathlib import Path


def test_with_does_not_close(tmp_path: Path) -> None:
    with sqlite3.connect(tmp_path / "test.db", autocommit=False) as conn:
        conn.execute("CREATE TABLE t (x INTEGER)")
