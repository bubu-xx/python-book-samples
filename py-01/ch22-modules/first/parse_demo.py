import argparse

parser = argparse.ArgumentParser(prog="warikan")
parser.add_argument("total", type=int)
parser.add_argument("people", type=int)
parser.add_argument("--unit", type=int, default=1)

args = parser.parse_args(["10000", "3"])
print(args)
args = parser.parse_args(["10000", "3", "--unit", "100"])
print(args.total + 1, args.unit)
parser.parse_args(["10000"])
print("ここは表示されない")
