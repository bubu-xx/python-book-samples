import httpx2

url = "http://warehouse.test/v1/warehouses/tokyo/movements?since=2026-11-12&cursor=2"
for params in [None, {}, {"since": "2026-11-12"}]:
    print(params, "→", httpx2.Request("GET", url, params=params).url)
