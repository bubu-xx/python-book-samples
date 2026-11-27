from stockrep.tools import retry

decorate = retry(on=(ConnectionError,))
print("retry(…) が返したもの:", decorate.__qualname__)


def fetch_stock() -> dict[str, int]:
    """倉庫の在庫を取ってくる。"""
    return {"MD-1001": 33}


wrapper = decorate(fetch_stock)
print("decorate(…) が返したもの:", wrapper.__qualname__, wrapper.__doc__)
print("元の関数をたどれる:", wrapper.__wrapped__ is fetch_stock)
print(wrapper())


@retry
def fetch_again() -> dict[str, int]:
    return {"MD-1001": 33}
