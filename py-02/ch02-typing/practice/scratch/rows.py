import csv
from typing import TypedDict, cast


class Row(TypedDict):
    date: str
    sku: str
    warehouse: str
    kind: str
    quantity: str


def quantity(row: Row) -> int:
    return int(row["quantitiy"])


with open("data/movements.csv", encoding="utf-8", newline="") as f:
    for raw in csv.DictReader(f):
        print(quantity(raw))
        print(quantity(cast(Row, raw)))
