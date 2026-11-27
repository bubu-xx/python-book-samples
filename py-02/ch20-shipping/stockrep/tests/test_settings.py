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


def test_token_is_hidden_when_shown() -> None:
    settings = load_settings(environ={"STOCKREP_API_TOKEN": "t0ken-for-test"})
    assert settings.api_token is not None
    assert settings.api_token.get_secret_value() == "t0ken-for-test"
    assert "t0ken-for-test" not in repr(settings)


def test_token_in_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "stockrep.toml"
    path.write_text('[api]\ntoken = "t0ken-for-test"\n', encoding="utf-8")
    with pytest.raises(SettingsError, match="STOCKREP_API_TOKEN") as info:
        load_settings(path, environ={})
    assert "t0ken-for-test" not in str(info.value)


def test_errors_do_not_show_input() -> None:
    with pytest.raises(SettingsError) as info:
        load_settings(environ={"STOCKREP_API_TOKN": "t0ken-for-test"})
    assert "t0ken-for-test" not in str(info.value)


def test_web_token_in_file_is_rejected(tmp_path: Path) -> None:
    path = tmp_path / "stockrep.toml"
    path.write_text('[web]\nwrite_token = "w-secret"\n', encoding="utf-8")
    with pytest.raises(SettingsError, match="STOCKREP_WEB_WRITE_TOKEN") as info:
        load_settings(path, environ={})
    assert "w-secret" not in str(info.value)
