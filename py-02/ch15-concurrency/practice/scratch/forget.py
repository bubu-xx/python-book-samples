import asyncio


async def fetch(name: str) -> str:
    await asyncio.sleep(0.1)
    return name


async def main() -> None:
    print("東京に頼みます")
    fetch("東京")  # await を忘れた


asyncio.run(main())
