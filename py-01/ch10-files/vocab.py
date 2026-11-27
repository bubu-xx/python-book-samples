import json
from pathlib import Path

VOCAB = Path("vocab.json")                              # ← 保存先のパス


def load_words(path: Path) -> dict[str, str]:
    """単語帳を読み戻す。ファイルがなければ空の辞書を返す。"""
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:                           # ← 初めて起動したとき
        return {}


def save_words(path: Path, words: dict[str, str]) -> None:
    """単語帳を JSON にして保存する（前の中身は書き直す）。"""
    path.write_text(json.dumps(words, ensure_ascii=False, indent=2), encoding="utf-8")


words = load_words(VOCAB)
print(f"登録済み {len(words)} 語")
while True:
    line = input("英単語 意味（空で終わる）： ").strip()
    if line == "":
        break
    parts = line.split(maxsplit=1)                      # ← 最初の空白で2つに分ける
    if len(parts) != 2:
        print("  「英単語 意味」の形で入力してください")
        continue
    english, meaning = parts
    words[english] = meaning
save_words(VOCAB, words)
print(f"{len(words)} 語を保存しました")
