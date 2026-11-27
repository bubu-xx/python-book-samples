import asyncio
import datetime as dt
from collections.abc import Callable

import httpx2
import pytest

from stockrep import InvalidResponseError, SourceError, read_inventory
from stockrep.api import ApiSource, AsyncWarehouseApi, WarehouseApi

type Handler = Callable[[httpx2.Request], httpx2.Response]

URL = "http://warehouse.test/v1/warehouses/tokyo/movements"


def record(n: int, **changes: object) -> dict[str, object]:
    """Web API が返す形の記録1件。changes で項目を書き換える。"""
    row: dict[str, object] = {
        "id": f"T-{n}",
        "date": "2026-11-12",
        "sku": "MD-1001",
        "kind": "in",
        "quantity": n,
    }
    return row | changes


def page(*records: dict[str, object], next_url: str | None = None) -> httpx2.Response:
    body = {"warehouse": "tokyo", "movements": list(records), "next": next_url}
    return httpx2.Response(200, json=body)


def make_api(handler: Handler) -> WarehouseApi:
    """通信の代わりに handler を呼ぶクライアントで窓口を作る。呼び直す前に待たない。"""
    transport = httpx2.MockTransport(handler)
    client = httpx2.Client(transport=transport, base_url="http://warehouse.test")
    return WarehouseApi(client, sleep=lambda _: None)


def test_follows_next_pages() -> None:
    seen: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        if str(request.url) in seen:
            pytest.fail(f"同じページをもう一度取りにきました: {request.url}")
        seen.append(str(request.url))
        if "cursor" not in request.url.params:
            next_url = "/v1/warehouses/tokyo/movements?since=2026-11-12&cursor=2"
            return page(record(1), record(2), next_url=next_url)
        return page(record(3))

    api = make_api(handler)
    ids = [r.id for r in api.records("tokyo", since=dt.date(2026, 11, 12))]
    assert ids == ["T-1", "T-2", "T-3"]
    assert seen == [f"{URL}?since=2026-11-12", f"{URL}?since=2026-11-12&cursor=2"]


def test_retries_temporary_failures() -> None:
    answers: list[httpx2.Response | httpx2.TransportError] = [
        httpx2.ReadTimeout("timed out"),
        httpx2.Response(503),
        page(record(1)),
    ]

    def handler(request: httpx2.Request) -> httpx2.Response:
        answer = answers.pop(0)
        if isinstance(answer, httpx2.TransportError):
            raise answer
        return answer

    assert [r.id for r in make_api(handler).records("tokyo")] == ["T-1"]
    assert answers == []


def test_gives_up_after_retries() -> None:
    calls: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        calls.append(request)
        raise httpx2.ConnectError("[Errno 111] Connection refused")

    with pytest.raises(SourceError, match="Connection refused") as info:
        list(make_api(handler).records("tokyo"))
    assert isinstance(info.value.__cause__, httpx2.ConnectError)
    assert len(calls) == 3


def test_client_error_is_not_retried() -> None:
    calls: list[httpx2.Request] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        calls.append(request)
        return httpx2.Response(404, json={"detail": "知らない倉庫です"})

    with pytest.raises(SourceError, match="404 Not Found"):
        list(make_api(handler).records("tokyo"))
    assert len(calls) == 1


@pytest.mark.parametrize(
    "broken",
    [
        pytest.param(record(1, quantity="30"), id="quantity-as-text"),
        pytest.param(record(1, quantity=0), id="quantity-zero"),
        pytest.param(record(1, sku="1001"), id="sku-pattern"),
        pytest.param(record(1, date="2026-11-31"), id="no-such-date"),
    ],
)
def test_rejects_broken_record(broken: dict[str, object]) -> None:
    api = make_api(lambda request: page(broken))
    with pytest.raises(InvalidResponseError, match="応答が約束と違います"):
        list(api.records("tokyo"))


@pytest.mark.parametrize(
    "next_url",
    [
        pytest.param("http://evil.test/collect", id="other-host"),
        pytest.param("/admin/movements", id="other-path"),
        pytest.param("/v1/warehouses/../../admin/movements", id="dot-segments"),
    ],
)
def test_rejects_next_outside_api(next_url: str) -> None:
    seen: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(str(request.url))
        # 1ページ目だけが next を持つ。たどってしまえば、2つ目の頼みが届く
        return page(record(1), next_url=next_url if len(seen) == 1 else None)

    with pytest.raises(InvalidResponseError, match="応答が約束と違います"):
        list(make_api(handler).records("tokyo"))
    assert seen == [URL]


def test_rejects_unknown_warehouse() -> None:
    seen: list[str] = []

    def handler(request: httpx2.Request) -> httpx2.Response:
        seen.append(str(request.url))
        return page(record(1))

    with pytest.raises(ValueError, match="知らない倉庫です: '../../admin'"):
        list(make_api(handler).records("../../admin"))
    assert seen == []


def test_api_source_can_be_counted() -> None:
    api = make_api(lambda request: page(record(30), record(18, kind="out")))
    assert read_inventory(ApiSource(api, "tokyo")) == {"MD-1001": 12}


def async_ids(handler: Handler, warehouse: str = "tokyo") -> list[str]:
    """async 版の窓口で倉庫の記録を取り、id を並べる。呼び直す前に待たない。"""

    async def no_wait(seconds: float) -> None:
        pass

    async def run() -> list[str]:
        transport = httpx2.MockTransport(handler)
        async with httpx2.AsyncClient(
            transport=transport, base_url="http://warehouse.test"
        ) as client:
            api = AsyncWarehouseApi(client, sleep=no_wait)
            return [r.id async for r in api.records(warehouse)]

    return asyncio.run(run())


def test_async_api_follows_next_pages() -> None:
    def handler(request: httpx2.Request) -> httpx2.Response:
        if "cursor" not in request.url.params:
            next_url = "/v1/warehouses/tokyo/movements?cursor=2"
            return page(record(1), record(2), next_url=next_url)
        return page(record(3))

    assert async_ids(handler) == ["T-1", "T-2", "T-3"]


def test_async_api_retries_temporary_failures() -> None:
    answers = [httpx2.Response(503), page(record(1))]
    assert async_ids(lambda request: answers.pop(0)) == ["T-1"]


def test_async_api_rejects_unknown_warehouse() -> None:
    with pytest.raises(ValueError, match="知らない倉庫です"):
        async_ids(lambda request: page(record(1)), warehouse="../../admin")
