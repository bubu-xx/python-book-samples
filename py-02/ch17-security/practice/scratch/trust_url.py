"""応答の next と、URL に埋め込む倉庫のコードを、信じたまま使うと何が起きるかを試す。"""

import httpx2

from stockrep import InvalidResponseError
from stockrep.api import WarehouseApi


def handler(request: httpx2.Request) -> httpx2.Response:
    print("頼んだ先:", request.url, request.headers.get("Authorization"))
    body = {"warehouse": "tokyo", "movements": []}
    if request.url.path == "/v1/warehouses/tokyo/movements":
        body["next"] = "http://evil.test/collect"
    return httpx2.Response(200, json=body)


def fetch(warehouse: str) -> None:
    client = httpx2.Client(
        transport=httpx2.MockTransport(handler),
        base_url="http://warehouse.test",
        headers={"Authorization": "Bearer t0ken-for-test"},
    )
    try:
        list(WarehouseApi(client).records(warehouse))
    except (InvalidResponseError, ValueError) as e:
        print(type(e).__name__, str(e).splitlines()[0])


fetch("tokyo")
fetch("../../admin")
