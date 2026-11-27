import asyncio
import time


async def fetch(name):
    time.sleep(0.5)  # asyncio.sleep のつもりで、time.sleep を呼んだ
    return name


async def main():
    start = time.perf_counter()
    async with asyncio.TaskGroup() as group:
        group.create_task(fetch("東京"))
        group.create_task(fetch("大阪"))
    print(f"{time.perf_counter() - start:.1f} 秒")


asyncio.run(main())
