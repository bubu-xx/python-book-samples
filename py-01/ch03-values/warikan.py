total = int(input("合計金額（円）： "))
people = int(input("人数： "))

per_person = -(-total // people)              # ← 1人分を切り上げる
extra = per_person * people - total            # ← 集めすぎた金額

base = total // people                         # ← 1人分を切り捨てる
host = base + total % people                   # ← 幹事は端数も払う

print("【全員が同じ金額を払う】")
print("1人", per_person, "円（", extra, "円余る）")
print("【幹事が端数を払う】")
print("幹事", host, "円、ほかの人", base, "円")
