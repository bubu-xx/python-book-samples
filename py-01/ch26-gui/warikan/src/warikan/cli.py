"""割り勘の金額を計算するコマンド。"""

import argparse

from warikan.core import change, split_bill


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="割り勘の1人分の金額を計算します。")
    parser.add_argument("total", type=int, help="合計金額（円）")
    parser.add_argument("people", type=int, help="人数")
    parser.add_argument(
        "--unit", type=int, default=1, help="集める単位（円）。既定は1円"
    )
    args = parser.parse_args(argv)

    try:
        per_person = split_bill(args.total, args.people, args.unit)
    except ValueError as e:
        parser.error(str(e))
    print(f"1人 {per_person:,} 円")
    print(f"おつり {change(args.total, args.people, args.unit):,} 円")
    print(f"集める合計 {per_person * args.people:,} 円")


if __name__ == "__main__":
    main()
