"""倉庫システムの Web API から、入出庫の記録を取り込む。"""

import asyncio
import datetime as dt
import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable, Iterator
from dataclasses import dataclass

import httpx2
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from stockrep._tools import aretry, retry
from stockrep.errors import InvalidResponseError, SourceError
from stockrep.models import WAREHOUSES, Kind, Movement

logger = logging.getLogger(__name__)

RETRY_STATUS = frozenset({429, 500, 502, 503, 504})


class TemporaryStatusError(Exception):
    """呼び直せば通るかもしれない応答（RETRY_STATUS）。このモジュールの中だけで使う。"""


RETRYABLE = (httpx2.TransportError, TemporaryStatusError)

# 次のページの URL として受け付ける形：この Web API の、倉庫の記録のパスと問い合わせだけ
NEXT_PATTERN = r"^/v1/warehouses/[a-z]+/movements(\?[^#]*)?$"


class ApiMovement(BaseModel):
    """Web API が返す入出庫の記録1件。"""

    model_config = ConfigDict(frozen=True, strict=True)

    id: str
    date: dt.date
    sku: str = Field(pattern=r"^MD-\d{4}$")
    kind: Kind
    quantity: int = Field(gt=0)

    def to_movement(self, warehouse: str) -> Movement:
        """倉庫のコードを足して、stockrep の記録にする。"""
        return Movement(self.date, self.sku, warehouse, self.kind, self.quantity)


class MovementPage(BaseModel):
    """Web API の応答の1ページ。続きがあれば、next に次のページの URL が入る。"""

    model_config = ConfigDict(frozen=True, strict=True)

    warehouse: str
    movements: list[ApiMovement]
    next: str | None = Field(default=None, pattern=NEXT_PATTERN)


class WarehouseApi:
    """倉庫システムの Web API の窓口。"""

    def __init__(
        self,
        client: httpx2.Client,
        *,
        retries: int = 3,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        self._client = client
        self._get = retry(on=RETRYABLE, attempts=retries, sleep=sleep)(self._get_once)

    def records(
        self, warehouse: str, since: dt.date | None = None
    ) -> Iterator[ApiMovement]:
        """倉庫の記録を、次のページをたどりながら、1件ずつ出す。"""
        url: str | None = movements_path(warehouse)
        params = {"since": since.isoformat()} if since else None
        while url is not None:
            page = self._page(url, params)
            yield from page.movements
            url, params = page.next, None

    def _page(self, url: str, params: dict[str, str] | None) -> MovementPage:
        try:
            response = self._get(url, params)
        except RETRYABLE as e:
            raise _unreachable(url, e) from e
        return _read_page(response, url)

    def _get_once(self, url: str, params: dict[str, str] | None) -> httpx2.Response:
        logger.debug("GET %s %s", url, params)
        return _check_temporary(self._client.get(url, params=params))


class AsyncWarehouseApi:
    """倉庫システムの Web API の窓口（async 版）。WarehouseApi と同じ形で、await で待つ。"""

    def __init__(
        self,
        client: httpx2.AsyncClient,
        *,
        retries: int = 3,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._client = client
        self._get = aretry(on=RETRYABLE, attempts=retries, sleep=sleep)(self._get_once)

    async def records(
        self, warehouse: str, since: dt.date | None = None
    ) -> AsyncIterator[ApiMovement]:
        """倉庫の記録を、次のページをたどりながら、1件ずつ出す。"""
        url: str | None = movements_path(warehouse)
        params = {"since": since.isoformat()} if since else None
        while url is not None:
            page = await self._page(url, params)
            for record in page.movements:
                yield record
            url, params = page.next, None

    async def _page(self, url: str, params: dict[str, str] | None) -> MovementPage:
        try:
            response = await self._get(url, params)
        except RETRYABLE as e:
            raise _unreachable(url, e) from e
        return _read_page(response, url)

    async def _get_once(
        self, url: str, params: dict[str, str] | None
    ) -> httpx2.Response:
        logger.debug("GET %s %s", url, params)
        return _check_temporary(await self._client.get(url, params=params))


def movements_path(warehouse: str) -> str:
    """倉庫の記録のパス。知らない倉庫のコードは、URL に埋め込む前に止める。"""
    if warehouse not in WAREHOUSES:
        msg = f"知らない倉庫です: {warehouse!r}"
        raise ValueError(msg)
    return f"/v1/warehouses/{warehouse}/movements"


def _check_temporary(response: httpx2.Response) -> httpx2.Response:
    """呼び直せば通るかもしれない応答なら、TemporaryStatusError を送出する。"""
    if response.status_code in RETRY_STATUS:
        msg = f"{response.status_code} {response.reason_phrase}"
        raise TemporaryStatusError(msg)
    return response


def _unreachable(url: str, e: Exception) -> SourceError:
    """呼び直しても届かなかったことを表す SourceError を作る。"""
    return SourceError(f"倉庫の Web API が使えません: {url}（{e}）")


def _read_page(response: httpx2.Response, url: str) -> MovementPage:
    """応答を1ページのモデルにする。誤りの応答と約束と違う応答は、stockrep の例外にする。"""
    if response.is_error:
        status = f"{response.status_code} {response.reason_phrase}"
        msg = f"倉庫の Web API が {status} を返しました: {url}"
        raise SourceError(msg)
    try:
        return MovementPage.model_validate_json(response.content)
    except ValidationError as e:
        msg = f"倉庫の Web API の応答が約束と違います: {url}\n{e}"
        raise InvalidResponseError(msg) from e


@dataclass(frozen=True, slots=True)
class ApiSource:
    """倉庫の Web API から、1つの倉庫の記録を読む出どころ。"""

    api: WarehouseApi
    warehouse: str
    since: dt.date | None = None

    def movements(self) -> Iterator[Movement]:
        """記録を順に出す。呼ぶたびに、Web API に問い合わせ直す。"""
        for record in self.api.records(self.warehouse, self.since):
            yield record.to_movement(self.warehouse)
