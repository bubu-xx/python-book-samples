"""stockrep が送出する例外。"""


class StockrepError(Exception):
    """stockrep が送出する例外の元。使う側は、これ1つで受け止められる。"""


class SourceError(StockrepError):
    """記録の出どころを読めない（ファイルがない、読む権限がない、など）。"""


class InvalidRecordError(StockrepError):
    """記録の1行の中身が正しくない。"""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(f"{line}行目: {reason}")
        self.line = line
        self.reason = reason
