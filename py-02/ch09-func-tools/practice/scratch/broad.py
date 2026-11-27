import logging
from pathlib import Path

from stockrep.tools import retry

logging.basicConfig(format="%(levelname)s %(message)s")


@retry(on=(OSError,))
def read_note(path: Path) -> str:
    return path.read_text(encoding="utf-8")


try:
    read_note(Path("scratch/nothing.txt"))
except FileNotFoundError as e:
    print(f"{type(e).__name__}: {e}")
