def average(values: list[int]) -> float:
    return sum(values) / len(values)


scores = {"青木": [72, 85], "井上": []}
for name, values in scores.items():
    print(name, average(values))
