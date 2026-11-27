"""確定（コミット）の回数を変えて、2000件を書き込む時間を測る。"""

import sqlite3
import time
from itertools import batched
from pathlib import Path

rows = [(f"T-{n}", n) for n in range(2000)]
for size in [1, 500, 2000]:
    path = Path(f"scratch/commits-{size}.db")
    path.unlink(missing_ok=True)
    conn = sqlite3.connect(path, autocommit=False)
    with conn:
        conn.execute("CREATE TABLE m (id TEXT PRIMARY KEY, n INTEGER)")
    start = time.perf_counter()
    for batch in batched(rows, size):
        with conn:
            conn.executemany("INSERT INTO m VALUES (?, ?)", batch)
    seconds = time.perf_counter() - start
    conn.close()
    print(f"{size:4} 件ずつ確定する（{len(rows) // size:4} 回）: {seconds:.3f} 秒")
