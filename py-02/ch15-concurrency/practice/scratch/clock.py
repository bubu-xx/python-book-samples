"""stockrep のコマンドを動かし、経過時間と CPU 時間を表示する。"""

import sys
import time

from stockrep import cli


def main() -> int:
    wall, cpu = time.perf_counter(), time.process_time()
    status = cli.main(sys.argv[1:])
    wall, cpu = time.perf_counter() - wall, time.process_time() - cpu
    print(f"経過 {wall:.2f} 秒、CPU {cpu:.2f} 秒")
    return status


if __name__ == "__main__":
    sys.exit(main())
