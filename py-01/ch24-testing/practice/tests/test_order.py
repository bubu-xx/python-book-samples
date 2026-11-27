import pytest


@pytest.fixture
def ledger():
    print("\n準備：空の帳簿を用意します")
    entries = []
    yield entries
    print(f"後始末：帳簿の {len(entries)} 件を片付けます")


def test_add_one(ledger):
    print("テスト：1件足します")
    ledger.append(3334)
    assert ledger == [3334]


def test_add_two(ledger):
    print("テスト：2件足します")
    ledger.extend([3400, 2500])
    assert len(ledger) == 2
