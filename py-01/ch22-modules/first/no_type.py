import argparse

parser = argparse.ArgumentParser(prog="warikan")
parser.add_argument("total")
parser.add_argument("people")
args = parser.parse_args(["10000", "3"])
print(args)
print(-(-args.total // args.people))
