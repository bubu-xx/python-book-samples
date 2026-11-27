import logging
from pathlib import Path

logging.basicConfig(
    filename="warikan.log",
    encoding="utf-8",
    level=logging.DEBUG,
    format="%(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("warikan")


def split_bill(total: int, people: int) -> int:
    logger.debug("total=%d people=%d", total, people)
    return -(-total // people)


for people in [3, 0]:
    try:
        split_bill(10000, people)
    except ZeroDivisionError:
        logger.exception("人数 %d では計算できません", people)

print(Path("warikan.log").read_text(encoding="utf-8"))
