"""倉庫システムの Web API の代わりをする、手元で動かす試しのサーバー。

    uv run python scripts/fake_warehouse.py [--port 8765] [--page-size 100]
                                            [--delay 秒] [--fail-first 回数]

data/api/<倉庫のコード>.json の記録を、page-size 件ずつのページで返す。
自分の計算機（127.0.0.1）からのリクエストだけを受け付ける。
環境変数 FAKE_WAREHOUSE_TOKEN があれば、Authorization ヘッダーで、
そのトークンを求める（違えば 401 を返す）。
"""

import argparse
import hmac
import json
import os
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlencode, urlsplit

DATA = Path(__file__).resolve().parent.parent / "data" / "api"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"  # 1つの接続で、続けてリクエストを受け付ける
    page_size = 100
    delay = 0.0
    failures_left = 0
    token: str | None = None
    # failures_left を調べて減らす間、他のスレッドを待たせる
    lock = threading.Lock()

    def do_GET(self) -> None:
        time.sleep(self.delay)
        if not self._authorized():
            self._send(
                401, {"detail": "トークンが違います"}, {"WWW-Authenticate": "Bearer"}
            )
            return
        if self._take_failure():
            self._send(503, {"detail": "混み合っています"})
            return
        url = urlsplit(self.path)
        parts = url.path.split("/")
        if (
            len(parts) != 5
            or parts[1:3] != ["v1", "warehouses"]
            or parts[4] != "movements"
        ):
            self._send(404, {"detail": "見つかりません"})
            return
        path = DATA / f"{parts[3]}.json"
        if not path.is_file():
            self._send(404, {"detail": f"知らない倉庫です: {parts[3]}"})
            return
        query = parse_qs(url.query)
        since = query.get("since", [""])[0]
        start = int(query.get("cursor", ["0"])[0])
        rows = [r for r in json.loads(path.read_text("utf-8")) if r["date"] >= since]
        end = start + self.page_size
        next_url = None
        if end < len(rows):
            params = {"since": since, "cursor": end} if since else {"cursor": end}
            next_url = f"{url.path}?{urlencode(params)}"
        page = {"warehouse": parts[3], "movements": rows[start:end], "next": next_url}
        self._send(200, page)

    def _authorized(self) -> bool:
        """トークンを決めて起動したときは、Authorization ヘッダーのトークンを確かめる。"""
        if Handler.token is None:
            return True
        expected = f"Bearer {Handler.token}".encode()
        given = self.headers.get("Authorization", "").encode()
        # どこまで一致したかで、かかる時間が変わらない比べ方
        return hmac.compare_digest(given, expected)

    def _take_failure(self) -> bool:
        """最初に 503 を返す回数が残っていれば、1つ減らして True を返す。"""
        with Handler.lock:
            busy = Handler.failures_left > 0
            if busy:
                Handler.failures_left -= 1
        return busy

    def _send(
        self, status: int, body: object, headers: dict[str, str] | None = None
    ) -> None:
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        for name, value in (headers or {}).items():
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(data)


def main() -> None:
    parser = argparse.ArgumentParser(description="倉庫システムの試しのサーバー")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--page-size", type=int, default=100)
    parser.add_argument("--delay", type=float, default=0.0, help="応える前に待つ秒数")
    parser.add_argument(
        "--fail-first", type=int, default=0, help="最初に 503 を返す回数"
    )
    args = parser.parse_args()
    Handler.page_size = args.page_size
    Handler.delay = args.delay
    Handler.failures_left = args.fail_first
    Handler.token = os.environ.get("FAKE_WAREHOUSE_TOKEN")
    server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    print(f"http://127.0.0.1:{args.port} で待っています（Ctrl+C で止める）", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
