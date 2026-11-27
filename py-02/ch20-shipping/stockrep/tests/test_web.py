import datetime as dt
import sys
from collections.abc import Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from stockrep import Kind, Movement, SettingsError
from stockrep.settings import Settings
from stockrep.store import MovementStore
from stockrep.web import create_app, report_path

READ = {"Authorization": "Bearer r-token"}
WRITE = {"Authorization": "Bearer w-token"}


@pytest.fixture
def settings(tmp_path: Path) -> Settings:
    return Settings.model_validate(
        {
            "database_path": tmp_path / "stockrep.db",
            "reports_dir": tmp_path / "reports",
            "web_read_token": "r-token",
            "web_write_token": "w-token",
        }
    )


@pytest.fixture
def client(settings: Settings) -> Iterator[TestClient]:
    """3件の記録を入れたデータベースを使う、Web API のクライアント。"""
    day12, day13 = dt.date(2026, 11, 12), dt.date(2026, 11, 13)
    records = [
        ("T-1", Movement(day12, "MD-1001", "tokyo", Kind.IN, 30)),
        ("O-1", Movement(day12, "MD-1001", "osaka", Kind.IN, 5)),
        ("T-2", Movement(day13, "MD-1001", "tokyo", Kind.OUT, 8)),
    ]
    with MovementStore(settings.database_path) as store:
        store.save(records)
    with TestClient(create_app(settings)) as test_client:
        yield test_client


def test_inventory_of_one_warehouse(client: TestClient) -> None:
    response = client.get("/v1/inventory?warehouse=tokyo", headers=READ)
    assert response.status_code == 200
    assert response.json() == {
        "until": None,
        "warehouse": "tokyo",
        "items": [{"sku": "MD-1001", "quantity": 22}],
    }


def test_add_movement(client: TestClient) -> None:
    body = {
        "id": "W-1",
        "date": "2026-11-14",
        "sku": "MD-1001",
        "warehouse": "tokyo",
        "kind": "out",
        "quantity": 2,
    }
    created = client.post("/v1/movements", json=body, headers=WRITE)
    assert created.status_code == 201
    assert created.headers["Location"] == "/v1/movements/W-1"
    assert client.get("/v1/movements/W-1", headers=READ).json() == body
    stock = client.get("/v1/inventory/MD-1001", headers=READ).json()
    assert stock == {"sku": "MD-1001", "quantity": 25}
    again = client.post("/v1/movements", json=body, headers=WRITE)
    assert again.status_code == 409


@pytest.mark.parametrize(
    ("method", "headers", "expected"),
    [
        ("GET", {}, 401),
        ("GET", {"Authorization": "Bearer wrong"}, 401),
        ("GET", WRITE, 200),
        ("POST", READ, 403),
    ],
    ids=["no-token", "wrong-token", "write-can-read", "read-cannot-write"],
)
def test_tokens(
    client: TestClient, method: str, headers: dict[str, str], expected: int
) -> None:
    path = "/v1/movements" if method == "POST" else "/v1/inventory"
    response = client.request(method, path, headers=headers, json={})
    assert response.status_code == expected
    if expected == 401:
        assert response.headers["WWW-Authenticate"] == "Bearer"


def test_rejects_bad_values(client: TestClient) -> None:
    body = {
        "id": "W-1",
        "date": "2026-11-14",
        "sku": "MD-1001",
        "warehouse": "nagoya",
        "kind": "in",
        "quantity": 0,
    }
    response = client.post("/v1/movements", json=body, headers=WRITE)
    assert response.status_code == 422
    errors = response.json()["detail"]
    assert [e["loc"] for e in errors] == [["body", "warehouse"], ["body", "quantity"]]


def test_pages_follow_next(client: TestClient) -> None:
    first = client.get("/v1/movements?limit=2", headers=READ).json()
    assert [m["id"] for m in first["items"]] == ["O-1", "T-1"]
    assert first["next"] == "/v1/movements?limit=2&after=T-1"
    second = client.get(first["next"], headers=READ).json()
    assert [m["id"] for m in second["items"]] == ["T-2"]
    assert second["next"] is None
    unknown = client.get("/v1/movements?after=X-9", headers=READ)
    assert unknown.status_code == 422


def test_report_is_returned_as_text(client: TestClient, settings: Settings) -> None:
    settings.reports_dir.mkdir()
    (settings.reports_dir / "2026-11.txt").write_text(
        "MD-1001    22\n", encoding="utf-8"
    )
    response = client.get("/v1/reports/2026-11.txt", headers=READ)
    assert response.text == "MD-1001    22\n"
    assert response.headers["content-type"] == "text/plain; charset=utf-8"
    assert client.get("/v1/reports/2026-10.txt", headers=READ).status_code == 404


@pytest.mark.parametrize(
    "name", ["../stockrep.toml", "/etc/passwd", "a/../../b.txt", "2026-11.csv"]
)
def test_report_path_rejects_names(tmp_path: Path, name: str) -> None:
    with pytest.raises(ValueError, match="報告の名前として使えません"):
        report_path(tmp_path / "reports", name)


@pytest.mark.skipif(
    sys.platform == "win32", reason="シンボリックリンクを作る権限が要る"
)
def test_report_path_rejects_link_to_outside(tmp_path: Path) -> None:
    base = tmp_path / "reports"
    base.mkdir()
    (base / "secret.txt").symlink_to(tmp_path / "stockrep.toml")
    with pytest.raises(ValueError, match="報告の名前として使えません"):
        report_path(base, "secret.txt")


def test_store_failure_hides_path(client: TestClient, settings: Settings) -> None:
    settings.database_path.unlink()
    response = client.get("/v1/inventory", headers=READ)
    assert response.status_code == 500
    assert response.json() == {"detail": "記録のデータベースを使えません"}
    assert str(settings.database_path) not in response.text


def test_app_needs_tokens(tmp_path: Path) -> None:
    settings = Settings(database_path=tmp_path / "stockrep.db")
    with pytest.raises(SettingsError, match="STOCKREP_WEB_READ_TOKEN"):
        create_app(settings)


def test_openapi_lists_paths(client: TestClient) -> None:
    spec = client.get("/openapi.json").json()
    assert list(spec["paths"]) == [
        "/v1/inventory",
        "/v1/inventory/{sku}",
        "/v1/movements",
        "/v1/movements/{movement_id}",
        "/v1/reports/{name}",
    ]
