def parse(text: str) -> int:
    print("    parse に入った")
    number = int(text)
    print("    parse から戻る")
    return number


def total(texts: list[str]) -> int:
    print("  total に入った")
    result = 0
    for t in texts:
        result += parse(t)
    print("  total から戻る")
    return result


print("始める")
print(total(["120", "80", "3個"]))
print("終わる")
