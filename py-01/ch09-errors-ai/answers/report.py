def best(scores: list[int]) -> int:
    return scores[0]


def show(scores: list[int]) -> None:
    print(f"最高点：{best(scores)}")


show([])
