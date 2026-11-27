import sys
from contextlib import ExitStack
from pathlib import Path

from stockrep import WAREHOUSES, CsvSource, StockrepError
from stockrep.tools import atomic_write

out = Path("scratch/out")
out.mkdir(exist_ok=True)
try:
    with ExitStack() as stack:
        files = {
            code: stack.enter_context(atomic_write(out / f"{code}.csv"))
            for code in WAREHOUSES
        }
        for m in CsvSource(Path(sys.argv[1])).movements():
            print(m.date, m.sku, m.kind, m.quantity, sep=",", file=files[m.warehouse])
except StockrepError as e:
    print("止まりました:", e)
for path in sorted(out.iterdir()):
    print(path.name, len(path.read_text(encoding="utf-8").splitlines()), "行")
