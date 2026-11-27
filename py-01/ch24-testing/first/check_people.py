def split_bill(total: int, people: int) -> int:
    assert people > 0, "人数は1以上にしてください"
    return -(-total // people)


print(split_bill(10000, 0))
