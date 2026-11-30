import json
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote

JST = timezone(timedelta(hours=9), "JST")
HEADERS = {"User-Agent": "kaimono-study/0.1"}                       # ← 自分を名乗る
CACHE = Path("cache")
CACHE.mkdir(exist_ok=True)


def release_info(name: str, version: str) -> dict | None:
    path = CACHE / f"{name}-{version}.json"
    if path.exists():                                               # ← 使う項目は変わらないので、保存したものを使う
        return json.loads(path.read_text(encoding="utf-8"))
    url = f"https://pypi.org/pypi/{quote(name)}/{quote(version)}/json"
    req = urllib.request.Request(url, headers=HEADERS)
    data = None
    try:
        with urllib.request.urlopen(req, timeout=10) as res:        # ← いつも timeout を付ける
            data = json.load(res)
    except urllib.error.HTTPError as e:
        print(f"  {name} {version}：{e.code} {e.reason}")
    except urllib.error.URLError:
        print(f"  {name} {version}：つながりませんでした")
    except TimeoutError:
        print(f"  {name} {version}：時間内に返事がありませんでした")
    except ConnectionError:
        print(f"  {name} {version}：通信が途中で切れました")
    time.sleep(1)                                                   # ← 問い合わせたら、成否によらず間をあける
    if data is not None:
        path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    return data


for line in Path("packages.txt").read_text(encoding="utf-8").splitlines():
    name, version = line.split("==")
    data = release_info(name, version)
    if data is None:
        continue
    times = [datetime.fromisoformat(file["upload_time_iso_8601"]) for file in data["urls"]]
    uploaded = min(times).astimezone(JST)                           # ← いちばん早く公開されたファイルの時刻
    print(f"{name} {version}：{uploaded:%Y-%m-%d %H:%M} 公開（日本時間）、Python {data['info']['requires_python']}")
