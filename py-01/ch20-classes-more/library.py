from collections.abc import Iterator


class Item:
    kind = "本"                                        # ← クラスに書いた属性：子で上書きできる
    loan_days = 14

    def __init__(self, title: str) -> None:
        self.title = title

    def __repr__(self) -> str:
        return f"{type(self).__name__}({self.title!r})"

    def label(self) -> str:
        return f"［{self.kind}］{self.title}（{self.loan_days}日）"


class Magazine(Item):                                  # ← is-a：雑誌は資料の一種
    kind = "雑誌"
    loan_days = 7


class Dvd(Item):
    kind = "DVD"
    loan_days = 3

    def __init__(self, title: str, minutes: int) -> None:
        super().__init__(title)                        # ← 親の準備を呼ぶ
        self.minutes = minutes

    def label(self) -> str:
        return super().label() + f" {self.minutes}分"


class Shelf:
    def __init__(self, name: str) -> None:
        self.name = name
        self._items: list[Item] = []                   # ← has-a：本棚は資料を持つ
        self._lent: set[str] = set()

    def add(self, item: Item) -> None:
        self._items.append(item)

    def lend(self, title: str) -> None:
        if title not in self:                          # ← __contains__() が呼ばれる
            raise ValueError(f"この本棚にありません：{title}")
        self._lent.add(title)

    def __repr__(self) -> str:
        return f"Shelf({self.name!r}, {len(self)}点)"

    def __len__(self) -> int:
        return len(self._items)

    def __contains__(self, title: object) -> bool:
        return any(item.title == title for item in self._items)

    def __iter__(self) -> Iterator[Item]:
        yield from sorted(self._items, key=lambda item: item.title)

    @property
    def available(self) -> int:                        # ← 計算できる値はプロパティに
        return len(self) - len(self._lent)


shelf = Shelf("2階の棚")
shelf.add(Item("はじめての園芸"))
shelf.add(Magazine("月刊そらもよう 12月号"))
shelf.add(Dvd("星の観察入門", 45))
shelf.lend("星の観察入門")

print(shelf)
for item in shelf:
    mark = "貸出中" if item.title in shelf._lent else "\u3000" * 3
    print(mark, item.label())
print("貸し出せる数：", shelf.available)
print(list(shelf))
try:
    shelf.lend("料理の基本")
except ValueError as e:
    print(e)
