from .rates import RATE

print("shop.price を読み込みます")


def with_tax(price: int) -> int:
    return price * (100 + RATE) // 100
