"""作った配布物を、プロジェクトの外の使い捨ての環境に入れて、手早く確かめる。

    uv run --isolated --no-project --with 配布物のファイル scripts/smoke_test.py

確かめられなければ、理由を出して終了コード 1 で終わる。
"""

import datetime as dt
import importlib.metadata
import importlib.resources
import tempfile
from pathlib import Path

import stockrep
from stockrep import cli

CSV_TEXT = """\
date,sku,warehouse,kind,quantity
2026-11-02,MD-1001,tokyo,in,40
2026-11-04,MD-1001,tokyo,out,12
"""


def main() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "movements.csv"
        path.write_text(CSV_TEXT, encoding="utf-8")
        inventory = stockrep.read_inventory(path, until=dt.date(2026, 11, 30))
    if inventory != {"MD-1001": 28}:
        raise SystemExit(f"在庫の数が合いません: {inventory}")
    if not importlib.resources.files("stockrep").joinpath("py.typed").is_file():
        raise SystemExit("py.typed が入っていません")
    (command,) = importlib.metadata.entry_points(
        group="console_scripts", name="stockrep"
    )
    if command.load() is not cli.main:
        raise SystemExit("stockrep のコマンドの入口が、cli.main を指していません")
    where = Path(stockrep.__file__).parent.parent.name
    version = importlib.metadata.version("stockrep")
    print(f"stockrep {version} は動きます（{where} から読み込みました）")


if __name__ == "__main__":
    main()
