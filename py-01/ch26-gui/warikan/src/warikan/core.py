"""割り勘の計算をする関数。"""


def ceil_div(a: int, b: int) -> int:
    """a を b で割って、小数点以下を切り上げた整数を返す。"""
    return -(-a // b)


def split_bill(total: int, people: int, unit: int = 1) -> int:
    """1人分の金額を返す。

    total を people で割って1円未満を切り上げ、さらに unit 円単位に切り上げる。
    people が1より小さいときは ValueError を送出する。
    """
    if people < 1:
        raise ValueError(f"人数は1以上にしてください: {people}")
    return ceil_div(ceil_div(total, people), unit) * unit


def change(total: int, people: int, unit: int = 1) -> int:
    """1人分ずつ集めたときのおつりを返す。"""
    return split_bill(total, people, unit) * people - total
