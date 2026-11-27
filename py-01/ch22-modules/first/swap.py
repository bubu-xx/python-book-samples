import wari
from wari import split_bill


def no_round_up(total: int, people: int) -> int:
    return total // people


wari.split_bill = no_round_up
print(wari.split_bill(10000, 3))
print(split_bill(10000, 3))
