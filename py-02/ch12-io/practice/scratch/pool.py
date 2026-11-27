import logging

import httpx2

logging.basicConfig(level=logging.DEBUG, format="  %(message).19s")
logging.root.handlers[0].addFilter(
    lambda record: record.getMessage().startswith("connect_tcp.started")
)
url = "http://127.0.0.1:8765/v1/warehouses/tokyo/movements"
print("httpx2.get() で2回")
for _ in range(2):
    print("  GET", httpx2.get(url).status_code)
print("1つの Client で2回")
with httpx2.Client() as client:
    for _ in range(2):
        print("  GET", client.get(url).status_code)
