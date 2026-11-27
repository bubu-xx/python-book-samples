from typing import Literal, assert_never

type Kind = Literal["in", "out"]


def sign(kind: Kind) -> int:
    """在庫を増やす向きなら 1、減らす向きなら -1。"""
    match kind:
        case "in":
            return 1
        case "out":
            return -1
        case _:
            assert_never(kind)


sign("in")
sign("move")
