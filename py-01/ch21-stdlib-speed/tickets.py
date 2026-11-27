import heapq
from bisect import bisect_left
from collections import Counter
from itertools import count

tickets = [                                    # ← (受付の時刻〈分〉, 分類, 急ぎ度, 件名)
    (0, "故障", 2, "画面が映らない"),
    (3, "質問", 3, "保証の期間"),
    (5, "故障", 1, "電源が入らない"),
    (9, "返品", 2, "色違いが届いた"),
    (12, "質問", 3, "取扱説明書の場所"),
    (14, "故障", 1, "異音がする"),
]

WAIT_LIMITS = [20, 40]                         # ← 待ち時間の境目（分）
WAIT_LABELS = ["すぐ", "ふつう", "長い"]         # ← 20分以下・40分以下・それより長い

queue: list[tuple[int, int, int, str]] = []
order = count()
for minute, category, priority, title in tickets:
    entry = (priority, next(order), minute, title)   # ← 急ぎ度、同じなら受付の順
    heapq.heappush(queue, entry)

clock = 15
waits = Counter()
while queue:
    entry = heapq.heappop(queue)                     # ← いちばん急ぎのものを O(log n) で
    priority, _, minute, title = entry
    wait = clock - minute
    label = WAIT_LABELS[bisect_left(WAIT_LIMITS, wait)]            # ← 境目の表から区分を引く
    waits[label] += 1
    name = title.ljust(8, "\u3000")                  # ← 全角の空白で8文字の幅にそろえる
    print(f"{clock:>3}分 急ぎ度{priority} {name} 待ち {wait:>2}分（{label}）")
    clock += 10

print("待ち時間：", dict(waits))
print("分類：", Counter(category for _, category, _, _ in tickets).most_common())
