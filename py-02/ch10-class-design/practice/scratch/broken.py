from collections.abc import Iterator, Mapping


class Broken(Mapping[str, int]):
    def __getitem__(self, sku: str) -> int:
        raise KeyError(sku)

    def __iter__(self) -> Iterator[str]:
        return iter([])


Broken()
