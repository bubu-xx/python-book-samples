from kakeibo.models import make_entry
from kakeibo.storage import append, load


def test_load_missing_file(tmp_path):
    assert load(tmp_path / "none.csv") == []


def test_append_and_load(tmp_path):
    path = tmp_path / "kakeibo.csv"
    first = make_entry("2026-11-01", "食費", "1280", "スーパー")
    second = make_entry("2026-11-02", "交通", "420")
    append(path, first)
    append(path, second)

    assert load(path) == [first, second]
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines == [
        "day,category,amount,memo",
        "2026-11-01,食費,1280,スーパー",
        "2026-11-02,交通,420,",
    ]
