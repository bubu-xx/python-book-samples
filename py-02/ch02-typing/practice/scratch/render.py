from collections.abc import Callable

type Stock = dict[str, int]


def render(stock: Stock, line: Callable[[str, int], str]) -> list[str]:
    """品番の順に、line で1行ずつ作る。"""
    return [line(sku, qty) for sku, qty in sorted(stock.items())]


def plain(sku: str, qty: int) -> str:
    return f"{sku} {qty:>5}"


def tsv(sku: str, qty: str) -> str:
    return sku + "\t" + qty


render({"MD-1001": 33}, plain)
render({"MD-1001": 33}, tsv)
render({"MD-1001": 33}, lambda sku, qty: f"{sku}:{qty}")
