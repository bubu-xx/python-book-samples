prices = {"たまねぎ": 98, "にんじん": 68, "じゃがいも": 58, "牛肉": 498}   # ← 品名で値段を引く：辞書
sold_out = {"にんじん"}                                                       # ← あるかだけ調べる：集合

memo = {}                                                                     # ← 品名ごとに積み上げる：辞書
while True:
    line = input("品名 個数（空で終わる）： ").strip()
    if line == "":
        break
    parts = line.split()
    if len(parts) != 2 or not parts[1].isdecimal():
        print("  「品名 個数」の形で入力してください")
        continue
    name, count_text = parts                                                   # ← 決まった2つに分ける：アンパック
    memo[name] = memo.get(name, 0) + int(count_text)

total = 0
unknown = []                                                                  # ← 見つけた順に集める：リスト
for name in sorted(memo):
    count = memo[name]
    if name in sold_out:
        print(f"{name}：{count} 個（売り切れ）")
    elif name in prices:
        subtotal = prices[name] * count
        total += subtotal
        print(f"{name}：{count} 個 × {prices[name]} 円 = {subtotal} 円")
    else:
        unknown.append(name)
print(f"合計 {total} 円")
if unknown:
    print("値段表にない品：", ", ".join(unknown))
