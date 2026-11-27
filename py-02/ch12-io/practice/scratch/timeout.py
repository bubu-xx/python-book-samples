import time

import httpx2

with httpx2.Client(base_url="http://127.0.0.1:8765", timeout=0.5) as client:
    start = time.perf_counter()
    try:
        client.get("/v1/warehouses/tokyo/movements")
    except httpx2.TransportError as e:
        print(f"{type(e).__name__}: {e}（{time.perf_counter() - start:.1f} 秒）")
        print("TimeoutException の仲間か:", isinstance(e, httpx2.TimeoutException))
