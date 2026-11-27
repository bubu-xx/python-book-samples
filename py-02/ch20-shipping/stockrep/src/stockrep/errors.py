"""stockrep が送出する例外。"""


class StockrepError(Exception):
    """stockrep が送出する例外の元。使う側は、これ1つで受け止められる。"""


class SourceError(StockrepError):
    """記録の出どころを読めない（ファイルがない、読む権限がない、など）。"""


class InvalidResponseError(SourceError):
    """Web API の応答の中身が、約束した形と違う。"""


class InvalidRecordError(StockrepError):
    """記録の1行の中身が正しくない。"""

    def __init__(self, line: int, reason: str) -> None:
        super().__init__(line, reason)
        self.line = line
        self.reason = reason

    def __str__(self) -> str:
        return f"{self.line}行目: {self.reason}"


class SettingsError(StockrepError):
    """設定（設定のファイルと環境変数）の値が正しくない。"""


class StoreError(StockrepError):
    """記録を保存するデータベースを、開けない・読み書きできない。"""


class DuplicateMovementError(StoreError):
    """同じ id の記録が、すでにデータベースにある。"""
