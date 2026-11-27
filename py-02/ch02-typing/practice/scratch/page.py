class Page[T]:
    """一覧の1ページ分。"""

    def __init__(self, items: list[T], total: int) -> None:
        self.items = items
        self.total = total

    def first(self) -> T | None:
        return self.items[0] if self.items else None


page = Page(["MD-1001", "MD-1002"], total=4)
reveal_type(page)
reveal_type(page.first())
