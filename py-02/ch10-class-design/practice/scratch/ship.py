class NonNegativeStock(dict[str, int]):
    """在庫が負にならない辞書（のつもり）。"""

    def __setitem__(self, sku: str, qty: int) -> None:
        if qty < 0:
            msg = f"在庫が負になります: {sku} {qty}"
            raise ValueError(msg)
        super().__setitem__(sku, qty)


def ship(stock: dict[str, int], sku: str, qty: int) -> None:
    """出荷した数だけ減らす。"""
    stock[sku] = stock.get(sku, 0) - qty


stock = {"MD-1001": 2}
ship(stock, "MD-1001", 3)
print(stock)
ship(NonNegativeStock({"MD-1001": 2}), "MD-1001", 3)
