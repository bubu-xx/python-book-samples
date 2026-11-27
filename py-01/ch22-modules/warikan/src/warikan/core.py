"""割り勘の計算をする関数。"""


def split_bill(total: int, people: int, unit: int = 1) -> int:
    """1人分の金額を返す。unit 円単位に切り上げる。"""
    per_person = -(-total // people)
    return -(-per_person // unit) * unit


def change(total: int, people: int, unit: int = 1) -> int:
    """1人分ずつ集めたときのおつりを返す。"""
    return split_bill(total, people, unit) * people - total
