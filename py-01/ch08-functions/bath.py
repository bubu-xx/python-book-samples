WEEKDAYS = ["月", "火", "水", "木", "金"]                 # ← 変えない値は、大文字の名前で外に置く
WEEKEND = ["土", "日"]


def bath_fee(age: int, weekend: bool) -> int:          # ← 計算：input も print も使わない
    """年齢と、土日かどうかから、ゆずの湯の入浴料（円）を返す。"""
    if age <= 5:
        return 0
    if age <= 11:
        return 200
    if weekend:
        return 600
    if age >= 65:
        return 420
    return 520


def ask_age() -> int:                                  # ← 入力：正しい値が来るまで聞き直す
    """年齢を数字で入力してもらい、整数で返す。数字でなければ聞き直す。"""
    while True:
        text = input("年齢： ").strip()
        if text.isdecimal():
            return int(text)
        print("  年齢は数字で入力してください")


def ask_weekend() -> bool:
    """曜日を入力してもらい、土日なら True を返す。正しくなければ聞き直す。"""
    while True:
        day = input("曜日（月〜日）： ").strip()
        if day in WEEKEND:
            return True
        if day in WEEKDAYS:
            return False
        print("  曜日は 月 から 日 の1文字で入力してください")


age = ask_age()
weekend = ask_weekend()
print(f"入浴料は {bath_fee(age, weekend)} 円です")
