from datetime import date, timedelta

DAYS = ["月", "火", "水", "木", "金", "土", "日"]
LOAN = timedelta(days=14)                              # ← 貸し出しの期間
today = date(2026, 11, 15)

books = [                                              # ← 借りた日は ISO 8601 の形
    ("はじめての家庭菜園", "2026-11-03"),
    ("星の見える丘", "2026-11-10"),
    ("やさしい統計", "2026-10-30"),
    ("旅する台所", "2026-11-14"),
]

loans = []
for title, lent_text in books:
    due = date.fromisoformat(lent_text) + LOAN         # ← 文字 → 日付 → 足し算
    loans.append((due, title))

for due, title in sorted(loans):                       # ← タプルは返却日で並ぶ
    left = (due - today).days
    if left < 0:
        mark = f"（{-left}日過ぎています）"
    elif left <= 3:
        mark = f"（あと{left}日）"
    else:
        mark = ""
    print(f"{due:%m月%d日}（{DAYS[due.weekday()]}）{title}{mark}")
