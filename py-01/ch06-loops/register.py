total = 0                                        # ← 積み上げる
count = 0                                        # ← 数える
highest = 0
lowest = 0

while True:                                      # ← 番兵（空の入力）が来るまで
    text = input("金額（空で締める）： ").strip()
    if text == "":
        break
    if not text.isdecimal():
        print("  数字で入力してください")
        continue                                 # ← この回は数えずに飛ばす
    price = int(text)
    total += price
    count += 1
    if count == 1 or price > highest:            # ← 1つ目は、そのまま覚える
        highest = price
    if count == 1 or price < lowest:
        lowest = price

print(f"品数 {count} 点")
print(f"合計 {total:,} 円")
if count > 0:
    print(f"平均 {total / count:,.0f} 円")
    print(f"いちばん高い品 {highest:,} 円、いちばん安い品 {lowest:,} 円")
