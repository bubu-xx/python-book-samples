import re
import sys
import tomllib
from importlib.metadata import distributions

with open("pyproject.toml", "rb") as f:                       # ← tomllib はバイナリで開いたファイルを読む
    project = tomllib.load(f)["project"]

direct = {}
for spec in project["dependencies"]:
    name = re.split(r"[<>=!~ ;\[]", spec)[0]                  # ← re.split で、条件から名前だけ取る
    direct[name.lower()] = spec

installed = []
for dist in distributions():                                  # ← いま動いている環境に入っている全部の配布物
    installed.append((dist.metadata["Name"].lower(), dist.version))

print(f"{project['name']}：{sys.prefix} に入っているパッケージ")
for name, ver in sorted(installed):
    if name in direct:
        print(f"  {name:15} {ver:9} 自分で入れた（条件 {direct[name]}）")
    else:
        print(f"  {name:15} {ver:9} ほかのパッケージについてきた")
