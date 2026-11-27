from pathlib import Path

import pytest


@pytest.fixture(scope="session")
def big_csv(tmp_path: Path) -> Path:
    path = tmp_path / "big.csv"
    path.write_text("date,sku,warehouse,kind,quantity\n", encoding="utf-8")
    return path


def test_header(big_csv: Path) -> None:
    assert big_csv.read_text(encoding="utf-8").startswith("date,")
