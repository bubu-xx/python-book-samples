TAX_RATE = 10                                       # ← グローバル：ファイルのどこからでも読める


def with_tax(price: int) -> int:
    rate = TAX_RATE                                 # ← rate はローカル。TAX_RATE は G で見つかる
    return price + price * rate // 100


print(with_tax(1000))
print(rate)
