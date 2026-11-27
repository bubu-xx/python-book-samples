import re
from pathlib import Path

ORDER_NO = re.compile(r"KB-\d{4}-\d{5}")                                   # ← 形が固定：そのまま書く
DATE = re.compile(r"(?P<y>\d{4})[/.-](?P<m>\d{1,2})[/.-](?P<d>\d{1,2})")   # ← 区切りの違いを文字クラスで吸収
PHONE = re.compile(r"""
    (?<![0-9])        # 前が数字でない（長い数字の一部に合わないように）
    0[0-9]{1,4}       # 市外局番（半角の数字だけ）
    -[0-9]{1,4}
    -[0-9]{4}
    (?![0-9])         # 後ろが数字でない
""", re.VERBOSE)


def to_iso(m: re.Match) -> str:
    return f"{m['y']}-{int(m['m']):02}-{int(m['d']):02}"                  # ← 置き換えを関数で計算


lines = Path("inquiries.txt").read_text(encoding="utf-8").splitlines()
by_order = {}
masked = []
for line in lines:
    line = DATE.sub(to_iso, line)
    dates = []
    for m in DATE.finditer(line):
        dates.append(m.group())
    for order_no in ORDER_NO.findall(line):                                # ← 1行に複数あっても全部
        by_order.setdefault(order_no, []).extend(dates)
    masked.append(PHONE.sub("(電話番号)", line))                           # ← 人に見せる前に隠す

for order_no in sorted(by_order):
    print(order_no, "：", ", ".join(by_order[order_no]))
print("---")
for line in masked:
    print(line)
