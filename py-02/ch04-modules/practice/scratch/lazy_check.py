import sys

from stockrep import cli

print("json" in sys.modules)
cli.main(["data/movements.csv", "--json"])
print("json" in sys.modules)
