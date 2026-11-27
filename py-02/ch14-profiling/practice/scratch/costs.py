"""直す候補ごとに、1回の手間を timeit で測る。"""

import csv
import datetime as dt
import io
import timeit
from dataclasses import dataclass

from stockrep import Kind, Movement

TEXT = "date,sku,warehouse,kind,quantity\n" + "2026-11-02,MD-1001,tokyo,in,40\n" * 1000


@dataclass(slots=True)
class PlainMovement:
    """Movement から frozen だけを外した、比べるためのクラス。"""

    date: dt.date
    sku: str
    warehouse: str
    kind: Kind
    quantity: int


# 測る文の中で使う名前
NAMES = {
    "csv": csv,
    "io": io,
    "TEXT": TEXT,
    "Kind": Kind,
    "KINDS": {k.value: k for k in Kind},
    "Movement": Movement,
    "PlainMovement": PlainMovement,
    "DAY": dt.date(2026, 11, 2),
}

CANDIDATES = [
    ("for _ in csv.DictReader(io.StringIO(TEXT)): pass", 1000, "DictReader の1行"),
    ("for _ in csv.reader(io.StringIO(TEXT)): pass", 1000, "csv.reader の1行"),
    ('Kind("out")', 1, 'Kind("out")'),
    ('KINDS["out"]', 1, 'KINDS["out"]'),
    ('Movement(DAY, "MD-1001", "tokyo", Kind.IN, 40)', 1, "Movement(...)"),
    ('PlainMovement(DAY, "MD-1001", "tokyo", Kind.IN, 40)', 1, "PlainMovement(...)"),
]

for stmt, items, label in CANDIDATES:
    timer = timeit.Timer(stmt, globals=NAMES)
    number, _ = timer.autorange()
    best = min(timer.repeat(repeat=5, number=number))
    print(f"{best / number / items * 1e9:4.0f} ナノ秒  {label}")
