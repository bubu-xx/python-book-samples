"""pip-audit の JSON の結果から、弱点を ID ごとに1行ずつ出す。"""

import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
found: dict[tuple[str, str, str], list[str]] = {}
for dep in report["dependencies"]:
    for vuln in dep.get("vulns", []):
        found[dep["name"], dep["version"], vuln["id"]] = vuln["fix_versions"]
for (name, version, vuln_id), fixes in sorted(found.items()):
    print(f"{name} {version} {vuln_id} 直った版: {', '.join(fixes)}")
print(f"弱点 {len(found)} 件")
