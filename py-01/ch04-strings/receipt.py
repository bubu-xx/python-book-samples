FULL_SPACE = "\u3000"                      # ← 全角の空白（U+3000）
name = input("品名： ").strip()
price = int(input("単価（円）： "))
count = int(input("個数： "))
number = input("レシート番号： ").strip()

subtotal = price * count
tax = subtotal * 10 // 100                 # ← 消費税10%。1円未満は切り捨て
total = subtotal + tax

line = "-" * 28
print(line)
print(f"{'レシート':^24}")
print(f"No.{number.zfill(6)}")
print(line)
print(name)
print(f"  {price:>10,}円 × {count:>3}")
print(f"  {'小計'.ljust(4, FULL_SPACE)}{subtotal:>14,}円")
print(f"  {'消費税'.ljust(4, FULL_SPACE)}{tax:>14,}円")
print(f"  {'合計'.ljust(4, FULL_SPACE)}{total:>14,}円")
print(line)
