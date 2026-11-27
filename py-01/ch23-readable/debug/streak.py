def longest_streak(days: list[int]) -> int:
    """続けて日記を書いた、最も長い日数を返す。"""
    best = 0
    current = 1
    for i in range(1, len(days)):
        if days[i] == days[i - 1] + 1:
            current += 1
        else:
            best = max(best, current)
            current = 1
    return max(best, current)


def report(days: list[int]) -> str:
    return f"最長 {longest_streak(days)} 日続けて書きました"


print(report([1, 2, 3, 7, 8]))
print(report([10, 11, 12, 13]))
