age_text = input("年齢： ").strip()
day = input("曜日（月〜日）： ").strip()

if not age_text.isdecimal():                      # ← 先に入力を確かめる
    print("年齢は数字で入力してください")
elif len(day) != 1 or day not in "月火水木金土日":
    print("曜日は 月 から 日 の1文字で入力してください")
else:
    age = int(age_text)
    weekend = day == "土" or day == "日"          # ← 2か所で使う条件に名前を付ける
    if age <= 5:
        fee = 0
    elif age <= 11:
        fee = 200
    elif weekend:
        fee = 600
    else:
        fee = 520
    if age >= 65 and not weekend:
        fee -= 100
    print(f"入浴料は {fee} 円です")
