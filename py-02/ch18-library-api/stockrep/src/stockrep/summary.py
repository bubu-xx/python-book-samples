"""在庫の集計と報告。"""

import datetime as dt
from collections.abc import Iterable, Iterator
from warnings import deprecated

from stockrep.formatters import TextFormatter
from stockrep.inventory import Inventory
from stockrep.models import Movement
from stockrep.sources import MovementSource

type Stock = dict[str, int]


@deprecated(
    "stockrep 0.2.0 から非推奨で、1.0.0 で取り除く予定です。"
    "read_inventory() か Inventory.from_movements() を使ってください"
)
def totals(movements: Iterable[Movement], until: dt.date | None = None) -> Stock:
    """品番ごとの在庫数を返す。until を渡すと、その日までの記録で数える。"""
    return dict(Inventory.from_movements(movements, until))


def daily_net(movements: Iterable[Movement]) -> Iterator[tuple[dt.date, int]]:
    """日ごとの在庫の増減を、日付の順に出す。movements の並び順は問わない。

    日ごとの合計を辞書に集めてから出すので、持つのは日の数だけの組。
    """
    nets: dict[dt.date, int] = {}
    for m in movements:
        nets[m.date] = nets.get(m.date, 0) + m.signed_quantity
    for day in sorted(nets):
        yield day, nets[day]


@deprecated(
    "stockrep 0.2.0 から非推奨で、1.0.0 で取り除く予定です。"
    "Inventory.below() を使ってください"
)
def low_stock(stock: Stock, threshold: int) -> list[str]:
    """在庫数が threshold より少ない品番を返す。"""
    return Inventory(stock).below(threshold)


@deprecated(
    "stockrep 0.2.0 から非推奨で、1.0.0 で取り除く予定です。"
    "read_inventory() で数えてから FORMATTERS['text'].format() に渡してください"
)
def report(
    source: MovementSource,
    threshold: int | None = None,
    until: dt.date | None = None,
) -> list[str]:
    """報告の行を作る。until を渡すと、1行目にその日付を書く。"""
    inventory = Inventory.from_movements(source.movements(), until)
    lines = TextFormatter().format(inventory, until=until, threshold=threshold)
    return list(lines)
