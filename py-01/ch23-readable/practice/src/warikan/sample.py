def describe(paid, names):
    if paid == None:
        return "まだ誰も払っていません"
    l = len(names)
    shorten = lambda name: name[:2]
    return ", ".join(shorten(n) for n in names) + f"（{l} 人）"
