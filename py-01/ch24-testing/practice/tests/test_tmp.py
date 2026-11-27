def test_write_and_read(tmp_path):
    receipt = tmp_path / "receipt.txt"
    receipt.write_text("1人 3,334 円\n", encoding="utf-8")
    assert receipt.read_text(encoding="utf-8") == "1人 3,334 円\n"


def test_starts_empty(tmp_path):
    assert list(tmp_path.iterdir()) == []
