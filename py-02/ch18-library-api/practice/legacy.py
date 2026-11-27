from warnings import deprecated


@deprecated("old() は非推奨です。new() を使ってください")
def old():
    return "old"
