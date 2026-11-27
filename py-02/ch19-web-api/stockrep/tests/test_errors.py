import pickle

from stockrep import InvalidRecordError


def test_invalid_record_error_survives_pickle() -> None:
    sent = InvalidRecordError(3, "知らない倉庫です")
    received = pickle.loads(pickle.dumps(sent))  # noqa: S301  # 直前に自分で作ったバイト列
    assert (received.line, received.reason) == (3, "知らない倉庫です")
    assert str(received) == "3行目: 知らない倉庫です"
