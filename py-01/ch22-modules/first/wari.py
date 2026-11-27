def split_bill(total: int, people: int) -> int:
    """1人分の金額を返す。1円未満は切り上げる。"""
    return -(-total // people)


def change(total: int, people: int) -> int:
    """1人分ずつ集めたときのおつりを返す。"""
    return split_bill(total, people) * people - total


if __name__ == "__main__":
    print("確かめ：", split_bill(10000, 3), change(10000, 3))
