class Word:
    def __init__(self, spelling: str, meaning: str) -> None:
        self.spelling = spelling
        self.meaning = meaning
        self.correct = 0


apple = Word("apple", "りんご")
print(apple.meening)
