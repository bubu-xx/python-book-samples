import asyncio
import datetime as dt
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import httpx2
import pytest
import uvicorn

from stockrep import cli
from stockrep.settings import Settings


def test_main_uses_today_by_default(
    csv_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(cli, "today", lambda: dt.date(2026, 11, 3))
    cli.main(["report", str(csv_path)])
    assert capsys.readouterr().out == "2026-11-03 時点の在庫\nMD-1001    40\n"


@pytest.mark.slow
def test_runs_as_a_command(csv_path: Path) -> None:
    # ruff: ignore[S603]  # 動かすのは、今の Python と、自分で決めた引数だけ
    result = subprocess.run(
        [
            sys.executable,
            "-m",
            "stockrep",
            "report",
            str(csv_path),
            "--until",
            "2026-11-30",
        ],
        capture_output=True,
        encoding="utf-8",
        check=True,
    )
    assert result.stdout == "2026-11-30 時点の在庫\nMD-1001    28\nMD-1002    25\n"


def test_main_json(csv_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["report", str(csv_path), "--until", "2026-11-30", "--json"])
    assert capsys.readouterr().out == '{"MD-1001": 28, "MD-1002": 25}\n'


def test_invalid_record_exits_with_1(
    broken_csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["report", str(broken_csv_path)]) == 1
    assert capsys.readouterr().err == "stockrep: 3行目: 知らない倉庫です: nagoya\n"


def test_missing_file_exits_with_1(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "nothing.csv"
    assert cli.main(["report", str(path)]) == 1
    assert capsys.readouterr().err.startswith(f"stockrep: 記録を読めません: {path}")


def test_check_prints_every_error(
    broken_csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["check", str(broken_csv_path)]) == 1
    assert capsys.readouterr().err.splitlines() == [
        "stockrep: 3行目: 知らない倉庫です: nagoya",
        "stockrep: 5行目: invalid literal for int() with base 10: '十'",
        f"stockrep: {broken_csv_path} に正しくない行が 2 件あります",
    ]


def test_check_reports_missing_column_once(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "typo.csv"
    path.write_text(
        "date,sku,warehouse,kind,qty\n"
        "2026-11-02,MD-1001,tokyo,in,40\n"
        "2026-11-04,MD-1001,tokyo,out,12\n",
        encoding="utf-8",
    )
    assert cli.main(["check", str(path)]) == 1
    assert capsys.readouterr().err == "stockrep: 1行目: 列がありません: quantity\n"


@pytest.mark.slow
def test_check_files_in_processes(
    csv_path: Path, broken_csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    assert cli.main(["check", "-j", "2", str(csv_path), str(csv_path)]) == 0
    assert capsys.readouterr().out == "6 行とも正しい記録です\n"
    assert cli.main(["check", "-j", "2", str(csv_path), str(broken_csv_path)]) == 1
    assert capsys.readouterr().err.splitlines() == [
        "stockrep: 3行目: 知らない倉庫です: nagoya",
        "stockrep: 5行目: invalid literal for int() with base 10: '十'",
        f"stockrep: {broken_csv_path} に正しくない行が 2 件あります",
    ]


def test_main_reads_every_file(
    october_csv_path: Path, csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cli.main(["report", str(october_csv_path), str(csv_path), "--until", "2026-11-30"])
    lines = capsys.readouterr().out.splitlines()
    assert lines == ["2026-11-30 時点の在庫", "MD-1001    33", "MD-1002    25"]


def test_main_daily(csv_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["report", str(csv_path), "--daily", "--until", "2026-11-04"])
    assert capsys.readouterr().out == "2026-11-02    +40\n2026-11-04    -12\n"


def test_output_writes_file(csv_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "report.txt"
    assert (
        cli.main(["report", str(csv_path), "--until", "2026-11-30", "-o", str(out)])
        == 0
    )
    assert out.read_text(encoding="utf-8").splitlines() == [
        "2026-11-30 時点の在庫",
        "MD-1001    28",
        "MD-1002    25",
    ]


def test_output_untouched_on_error(broken_csv_path: Path, tmp_path: Path) -> None:
    out = tmp_path / "report.txt"
    out.write_text("前回の報告\n", encoding="utf-8")
    assert cli.main(["report", str(broken_csv_path), "-o", str(out)]) == 1
    assert out.read_text(encoding="utf-8") == "前回の報告\n"


def test_main_csv(csv_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    cli.main(["report", str(csv_path), "--until", "2026-11-30", "--format", "csv"])
    assert capsys.readouterr().out == "sku,quantity\nMD-1001,28\nMD-1002,25\n"


def test_by_warehouse(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "movements.csv"
    path.write_text(
        "date,sku,warehouse,kind,quantity\n"
        "2026-11-02,MD-1002,tokyo,in,40\n"
        "2026-11-03,MD-1001,osaka,in,7\n"
        "2026-11-04,MD-1002,tokyo,out,12\n"
        "2026-11-05,MD-1001,tokyo,in,25\n"
        "2026-11-06,MD-1001,osaka,in,99\n",
        encoding="utf-8",
    )
    assert (
        cli.main(["report", str(path), "--until", "2026-11-05", "--by-warehouse"]) == 0
    )
    assert capsys.readouterr().out.splitlines() == [
        "大阪倉庫",
        "MD-1001     7",
        "東京倉庫",
        "MD-1001    25",
        "MD-1002    28",
    ]


def test_by_warehouse_tells_low_stock(
    csv_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    cli.main(
        [
            "report",
            str(csv_path),
            "--until",
            "2026-11-30",
            "--by-warehouse",
            "--threshold",
            "26",
        ]
    )
    assert capsys.readouterr().out.splitlines() == [
        "大阪倉庫",
        "MD-1002    25",
        "在庫が少ない: MD-1002",
        "東京倉庫",
        "MD-1001    28",
    ]


def test_bad_setting_stops_at_start(
    csv_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("STOCKREP_API_TIMEOUT", "すぐ")
    assert cli.main(["report", str(csv_path)]) == 1
    assert capsys.readouterr().err.startswith("stockrep: 設定が正しくありません:\n")


def fake_client(
    *responses: httpx2.Response,
) -> Callable[[Settings], httpx2.AsyncClient]:
    """cli.make_client の代わり。届いた順に responses を返すクライアントを作る。"""
    answers = list(responses)

    def make(settings: Settings) -> httpx2.AsyncClient:
        transport = httpx2.MockTransport(lambda request: answers.pop(0))
        return httpx2.AsyncClient(transport=transport, base_url=str(settings.api_url))

    return make


def test_fetch_writes_csv(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    row = {"id": "T-1", "date": "2026-11-12", "sku": "MD-1001", "kind": "in"}
    body = {"warehouse": "tokyo", "movements": [row | {"quantity": 30}]}
    monkeypatch.setattr(
        cli, "make_client", fake_client(httpx2.Response(200, json=body))
    )
    out = tmp_path / "api.csv"
    assert cli.main(["fetch", "tokyo", "-o", str(out)]) == 0
    assert out.read_text(encoding="utf-8").splitlines() == [
        "date,sku,warehouse,kind,quantity",
        "2026-11-12,MD-1001,tokyo,in,30",
    ]


def test_make_client_uses_settings() -> None:
    settings = Settings.model_validate(
        {"api_url": "http://warehouse.test", "api_timeout": 2.5}
    )

    async def check() -> None:
        async with cli.make_client(settings) as client:
            assert client.base_url == "http://warehouse.test/"
            assert client.timeout == httpx2.Timeout(2.5)

    asyncio.run(check())


@pytest.mark.parametrize(
    ("token", "expected"),
    [(None, None), ("t0ken-for-test", "Bearer t0ken-for-test")],
    ids=["no-token", "token"],
)
def test_make_client_sends_token(token: str | None, expected: str | None) -> None:
    settings = Settings.model_validate({"api_token": token})

    async def check() -> None:
        async with cli.make_client(settings) as client:
            assert client.headers.get("Authorization") == expected

    asyncio.run(check())


def test_fetch_db_twice_saves_once(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    row = {"id": "T-1", "date": "2026-11-12", "sku": "MD-1001", "kind": "in"}
    body = {"warehouse": "tokyo", "movements": [row | {"quantity": 30}]}
    responses = [httpx2.Response(200, json=body) for _ in range(2)]
    monkeypatch.setattr(cli, "make_client", fake_client(*responses))
    assert cli.main(["fetch", "tokyo", "--db"]) == 0
    assert cli.main(["fetch", "tokyo", "--db"]) == 0
    assert cli.main(["report", "--db", "--until", "2026-11-30"]) == 0
    assert capsys.readouterr().out.splitlines() == [
        "東京倉庫: 1 件を保存しました",
        "東京倉庫: 1 件を保存しました",
        "2026-11-30 時点の在庫",
        "MD-1001    30",
    ]


def test_report_needs_csv_or_db() -> None:
    with pytest.raises(SystemExit) as e:
        cli.main(["report"])
    assert e.value.code == 2


def test_report_db_needs_database(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["report", "--db"]) == 1
    message = capsys.readouterr().err
    assert message == "stockrep: データベースがありません: stockrep.db\n"


def one_record(code: str) -> httpx2.Response:
    """倉庫 code の記録を1件だけ返す応答。"""
    row = {"id": f"{code}-1", "date": "2026-11-12", "sku": "MD-1001", "kind": "in"}
    body = {"warehouse": code, "movements": [row | {"quantity": 5}]}
    return httpx2.Response(200, json=body)


def test_fetch_overlaps_warehouses(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    waiting = 0
    most = 0

    async def handler(request: httpx2.Request) -> httpx2.Response:
        nonlocal waiting, most
        waiting += 1
        most = max(most, waiting)
        # 応える前に待つ。待っている間に、もう1つの倉庫の頼みが届くか
        await asyncio.sleep(0.01)
        waiting -= 1
        return one_record(request.url.path.split("/")[3])

    def make(settings: Settings) -> httpx2.AsyncClient:
        transport = httpx2.MockTransport(handler)
        return httpx2.AsyncClient(transport=transport, base_url=str(settings.api_url))

    monkeypatch.setattr(cli, "make_client", make)
    assert cli.main(["fetch", "tokyo", "osaka"]) == 0
    assert most == 2
    assert capsys.readouterr().out.splitlines() == [
        "date,sku,warehouse,kind,quantity",
        "2026-11-12,MD-1001,tokyo,in,5",
        "2026-11-12,MD-1001,osaka,in,5",
    ]


def test_fetch_failure_saves_nothing(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    async def handler(request: httpx2.Request) -> httpx2.Response:
        if "/osaka/" in request.url.path:
            return httpx2.Response(404, json={"detail": "知らない倉庫です"})
        await asyncio.sleep(0.01)
        return one_record("tokyo")

    def make(settings: Settings) -> httpx2.AsyncClient:
        transport = httpx2.MockTransport(handler)
        return httpx2.AsyncClient(transport=transport, base_url=str(settings.api_url))

    monkeypatch.setattr(cli, "make_client", make)
    assert cli.main(["fetch", "tokyo", "osaka", "--db"]) == 1
    url = "/v1/warehouses/osaka/movements"
    assert capsys.readouterr().err.splitlines() == [
        f"stockrep: 倉庫の Web API が 404 Not Found を返しました: {url}",
        "stockrep: 取り込めなかった倉庫が 1 つあります",
    ]
    assert not Path("stockrep.db").exists()


def test_serve_runs_uvicorn(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[dict[str, object]] = []
    monkeypatch.setattr(uvicorn, "run", lambda app, **options: calls.append(options))
    monkeypatch.setenv("STOCKREP_WEB_READ_TOKEN", "r-token")
    monkeypatch.setenv("STOCKREP_WEB_WRITE_TOKEN", "w-token")
    assert cli.main(["serve", "--port", "8123"]) == 0
    assert calls == [{"host": "127.0.0.1", "port": 8123}]


def test_serve_needs_tokens(capsys: pytest.CaptureFixture[str]) -> None:
    assert cli.main(["serve"]) == 1
    assert "STOCKREP_WEB_READ_TOKEN" in capsys.readouterr().err
