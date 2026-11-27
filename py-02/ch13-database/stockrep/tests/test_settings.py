from pathlib import Path

import pytest

from stockrep import SettingsError
from stockrep.settings import Settings, load_settings


def test_defaults() -> None:
    assert load_settings(environ={}) == Settings()


def test_environment_overrides_file(tmp_path: Path) -> None:
    path = tmp_path / "stockrep.toml"
    path.write_text(
        '[api]\nurl = "http://warehouse.test"\ntimeout = 2.5\n', encoding="utf-8"
    )
    settings = load_settings(path, environ={"STOCKREP_API_TIMEOUT": "10"})
    assert str(settings.api_url) == "http://warehouse.test/"
    assert settings.api_timeout == 10.0
    assert settings.api_retries == 3


def test_database_path_from_environment() -> None:
    settings = load_settings(environ={"STOCKREP_DATABASE_PATH": "data/stock.db"})
    assert settings.database_path == Path("data/stock.db")


@pytest.mark.parametrize(
    "environ",
    [
        pytest.param({"STOCKREP_API_TIMEOUT": "すぐ"}, id="not-a-number"),
        pytest.param({"STOCKREP_API_RETRIES": "0"}, id="zero-retries"),
        pytest.param({"STOCKREP_API_URL": "127.0.0.1:8765"}, id="no-scheme"),
        pytest.param({"STOCKREP_API_TIMOUT": "10"}, id="unknown-name"),
    ],
)
def test_rejects_bad_values(environ: dict[str, str]) -> None:
    with pytest.raises(SettingsError, match="^設定が正しくありません"):
        load_settings(environ=environ)


def test_rejects_broken_file(tmp_path: Path) -> None:
    path = tmp_path / "stockrep.toml"
    path.write_text("[api\n", encoding="utf-8")
    with pytest.raises(SettingsError, match="^設定のファイルを読めません"):
        load_settings(path, environ={})
