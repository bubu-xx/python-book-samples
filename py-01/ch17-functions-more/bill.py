def split_bill(total: int, people: int, *, unit: int = 1) -> int:
    per_person = -(-total // people)
    return -(-per_person // unit) * unit


print(split_bill(10000, 3))
print(split_bill(10000, 3, unit=100))
print(split_bill(people=4, total=10000, unit=500))
print(split_bill(10000, 3, 100))
