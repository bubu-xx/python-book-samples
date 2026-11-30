DEFAULTS = frozendict(shipping=550, free_over=5000)              # ← 変わらない決まり：frozendict


def make_counter(prefix: str):
    count = 0

    def next_id() -> str:
        nonlocal count                                           # ← E の count を書き換える
        count += 1
        return f"{prefix}-{count:05}"

    return next_id


def new_order(items: list[tuple[str, int]], notes: list[str] | None = None) -> dict:
    if notes is None:                                            # ← 変更可能な既定値の代わりに None
        notes = []
    subtotal = 0
    for _, price in items:
        subtotal += price
    shipping = 0 if subtotal >= DEFAULTS["free_over"] else DEFAULTS["shipping"]
    return {"items": list(items), "notes": list(notes),          # ← 渡されたリストは複製して持つ
            "subtotal": subtotal, "shipping": shipping}


def with_note(order: dict, note: str) -> dict:
    return order | {"notes": order["notes"] + [note]}            # ← 元の注文は変えず、新しい辞書を返す


next_order_id = make_counter("KB-2026")
cart = [("ノート", 320), ("万年筆", 4200)]
orders = {}
orders[next_order_id()] = new_order(cart)
cart.append(("インク", 650))                                     # ← あとでかごを変えても…
orders[next_order_id()] = new_order(cart, ["ギフト包装"])
first_id = "KB-2026-00001"
noted = with_note(orders[first_id], "午前に配達")

for order_id, order in orders.items():
    names = []
    for name, _ in order["items"]:
        names.append(name)
    total = f"{order['subtotal']} 円 + 送料 {order['shipping']} 円"
    print(order_id, "、".join(names), total, order["notes"])
print("メモを足した版：", noted["notes"], " 元の注文：", orders[first_id]["notes"])
