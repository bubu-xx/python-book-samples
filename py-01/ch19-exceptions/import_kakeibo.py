import csv
from pathlib import Path


class KakeiboError(Exception):                       # ← 道具の例外の親
    """家計簿のデータの誤り"""


class LineError(KakeiboError):                        # ← 行の番号を持つ例外
    def __init__(self, line_number: int, reason: str) -> None:
        super().__init__(f"{line_number}行目：{reason}")
        self.line_number = line_number


CATEGORIES = {"食費", "交通費", "日用品", "趣味"}
Record = tuple[str, str, int]


def parse_row(line_number: int, row: list[str]) -> Record:   # ← 送出するだけで、受け止めない
    if len(row) != 3:
        raise LineError(line_number, f"項目の数が {len(row)} です（3つのはず）")
    date, category, amount_text = row
    if category not in CATEGORIES:
        raise LineError(line_number, f"知らない分類です：{category}")
    try:
        amount = int(amount_text)
    except ValueError as e:
        reason = f"金額が数ではありません：{amount_text}"
        raise LineError(line_number, reason) from e   # ← 置き換えて原因をつなぐ
    if amount <= 0:
        raise LineError(line_number, f"金額は1円以上にしてください：{amount}")
    return date, category, amount


def load(path: Path) -> tuple[list[Record], list[LineError]]:
    records: list[Record] = []
    errors: list[LineError] = []
    with path.open(encoding="utf-8", newline="") as f:          # ← 例外が起きてもファイルは閉じる
        for line_number, row in enumerate(csv.reader(f), start=1):
            try:
                records.append(parse_row(line_number, row))
            except LineError as e:                              # ← 1行おかしくても続けると決めた場所
                errors.append(e)
    return records, errors


for name in ["import.csv", "import-old.csv"]:
    print(f"--- {name}")
    try:
        records, errors = load(Path(name))
    except FileNotFoundError:
        print("ファイルが見つかりません")
    else:
        total = sum(amount for _, _, amount in records)
        print(f"取り込んだ行：{len(records)} 行（合計 {total:,} 円）")
        for e in errors:
            print("  飛ばした行：", e)
