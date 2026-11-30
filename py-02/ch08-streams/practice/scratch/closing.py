import inspect
from contextlib import closing
from pathlib import Path

Path("scratch/small.csv").write_text(
    "date,sku,quantity\n2026-11-02,MD-1001,40\n2026-11-04,MD-1001,12\n",
    encoding="utf-8",
)


def read_lines(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            yield line.rstrip("\n")
    print("  読み終えました")


lines = read_lines("scratch/small.csv")
print(next(lines))
f = inspect.getgeneratorlocals(lines)["f"]
print("1行だけ読んだ:", inspect.getgeneratorstate(lines), f.closed)
lines.close()
print("close() の後:", inspect.getgeneratorstate(lines), f.closed)

lines = read_lines("scratch/small.csv")
next(lines)
f = inspect.getgeneratorlocals(lines)["f"]
lines = None
print("名前を外した後:", f.closed)

with closing(read_lines("scratch/small.csv")) as lines:
    print(next(lines))
    f = inspect.getgeneratorlocals(lines)["f"]
print("with を抜けた後:", f.closed)
