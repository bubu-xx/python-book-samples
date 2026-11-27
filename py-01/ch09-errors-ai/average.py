def average(prices: list[int]) -> float:
    if len(prices) == 0:
        return 0.0
    return sum(prices) / len(prices)


print(average([300, 450]))
print(average([]))
