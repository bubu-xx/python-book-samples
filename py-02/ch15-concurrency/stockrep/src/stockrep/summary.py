"""在庫の集計と報告。"""

import datetime as dt
import itertools
from collections.abc import Iterable, Iterator
from operator import attrgetter

from stockrep.formatters import TextFormatter
from stockrep.inventory import Inventory
from stockrep.models import Movement
from stockrep.sources import MovementSource

type Stock = dict[str, int]


def totals(movements: Iterable[Movement], until: dt.date | None = None) -> Stock:
    """品番ごとの在庫数を返す。until を渡すと、その日までの記録で数える。"""
    return dict(Inventory.from_movements(movements, until))


def daily_net(movements: Iterable[Movement]) -> Iterator[tuple[dt.date, int]]:
    """日ごとの在庫の増減を、日付の順に出す。

    movements は日付の順に並んでいること。並んでいないと、結果も日付の順に
    ならず、同じ日が何度も出ることがある。
    """
    for day, group in itertools.groupby(movements, key=attrgetter("date")):
        yield day, sum(m.signed_quantity for m in group)


def low_stock(stock: Stock, threshold: int) -> list[str]:
    """在庫数が threshold より少ない品番を返す。"""
    return Inventory(stock).below(threshold)


def report(
    source: MovementSource,
    threshold: int | None = None,
    until: dt.date | None = None,
) -> list[str]:
    """報告の行を作る。until を渡すと、1行目にその日付を書く。"""
    inventory = Inventory.from_movements(source.movements(), until)
    lines = TextFormatter().format(inventory, until=until, threshold=threshold)
    return list(lines)
