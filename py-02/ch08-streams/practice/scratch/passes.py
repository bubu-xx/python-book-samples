from collections.abc import Collection


def summarize(quantities: Collection[int]) -> str:
    """件数・合計・最大を1行にする。quantities は何度でもたどれること。"""
    largest = max(quantities, default=0)
    return f"{len(quantities)} 件、合計 {sum(quantities)}、最大 {largest}"


rows = ["40", "12", "25"]
print(summarize([int(r) for r in rows]))
print(summarize(int(r) for r in rows))
