import json
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class Word:
    MASTERED = 3                                                  # ← 型を書かないのでフィールドにならない：クラス属性

    spelling: str
    meaning: str
    correct: int = 0

    def __post_init__(self) -> None:
        self.spelling = self.spelling.strip().lower()             # ← 作るときに値をそろえる

    def record(self, answer: str) -> bool:
        ok = answer.strip() == self.meaning
        if ok:
            self.correct += 1
        return ok

    def is_mastered(self) -> bool:
        return self.correct >= self.MASTERED


class WordBook:
    def __init__(self) -> None:
        self.words: list[Word] = []
        self.index: dict[str, Word] = {}                          # ← つづりで引く：辞書（ハッシュ表）

    def add(self, spelling: str, meaning: str) -> Word:
        word = Word(spelling, meaning)
        if word.spelling in self.index:
            raise ValueError(f"{word.spelling} はもう登録されています")
        self.words.append(word)
        self.index[word.spelling] = word
        return word

    def find(self, spelling: str) -> Word | None:
        return self.index.get(spelling.strip().lower())

    def to_review(self) -> list[Word]:
        result = []
        for word in self.words:
            if not word.is_mastered():
                result.append(word)
        return result

    def save(self, path: Path) -> None:
        data = []
        for word in self.words:
            data.append(asdict(word))                             # ← データクラスを辞書に直して JSON へ
        text = json.dumps(data, ensure_ascii=False, indent=2)
        path.write_text(text, encoding="utf-8")


def load_wordbook(path: Path) -> WordBook:
    book = WordBook()
    for item in json.loads(path.read_text(encoding="utf-8")):
        word = book.add(item["spelling"], item["meaning"])        # ← add() を通すので、つづりがそろう
        word.correct = item["correct"]
    return book


book = WordBook()
book.add("apple", "りんご")
book.add("Borrow ", "借りる")
book.add("certain", "確かな")
for answer in ["借りる", "借りる", "借りる"]:
    book.find("borrow").record(answer)
book.find("apple").record("みかん")
book.save(Path("wordbook.json"))

book2 = load_wordbook(Path("wordbook.json"))
print("復習する単語：")
for word in book2.to_review():
    print(" ", word)
print("BORROW を覚えたか：", book2.find("BORROW").is_mastered())
print(book2.find("dog"))
try:
    book2.add("apple", "りんご")
except ValueError as e:
    print("登録できません：", e)
