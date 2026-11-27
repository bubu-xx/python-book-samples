import argparse
import random


def main() -> None:
    parser = argparse.ArgumentParser(description="サイコロを振ります。")
    parser.add_argument("--sides", type=int, default=6, help="面の数")
    parser.add_argument("--count", type=int, default=1, help="振る回数")
    parser.add_argument("--seed", type=int, default=None, help="乱数の出発点")
    parser.add_argument("--total", action="store_true", help="合計も表示する")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)
    rolls = [random.randint(1, args.sides) for _ in range(args.count)]
    line = " ".join(str(r) for r in rolls)
    if args.total:
        line += f"（合計 {sum(rolls)}）"
    print(line)


if __name__ == "__main__":
    main()
