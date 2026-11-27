"""Depends の yield の前後と、処理の関数が、どのスレッドで動くかを見る。"""

import asyncio
import threading
import time
from collections.abc import Iterator
from typing import Annotated

import httpx2
from fastapi import Depends, FastAPI

names: dict[int, str] = {}


def where(n: int, step: str) -> None:
    """リクエスト n の step を、動いたスレッドの名前（A、B、…）とともに表示する。"""
    ident = threading.get_ident()
    names.setdefault(ident, "ABCDEFGH"[len(names)])
    print(f"{n}: {step} スレッド{names[ident]}")


def resource(n: int) -> Iterator[None]:
    where(n, "準備")
    yield
    where(n, "後始末")


app = FastAPI()


@app.get("/{n}")
def index(n: int, _: Annotated[None, Depends(resource)]) -> None:
    time.sleep(0.1)
    where(n, "処理")


async def main() -> None:
    transport = httpx2.ASGITransport(app=app)
    async with httpx2.AsyncClient(transport=transport, base_url="http://t") as client:
        await asyncio.gather(*(client.get(f"/{n}") for n in [1, 2]))


asyncio.run(main())
