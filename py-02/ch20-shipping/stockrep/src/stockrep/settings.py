"""stockrep の設定を、既定値・設定のファイル・環境変数から読む。"""

import os
import tomllib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, SecretStr, ValidationError

from stockrep.errors import SettingsError

ENV_PREFIX = "STOCKREP_"


class Settings(BaseModel):
    """stockrep の設定。作った後は変えられない。"""

    # 誤りの知らせに、受け取った値を写さない（トークンを画面と記録に出さない）
    model_config = ConfigDict(frozen=True, extra="forbid", hide_input_in_errors=True)

    api_url: HttpUrl = HttpUrl("http://127.0.0.1:8765")
    api_timeout: float = Field(default=5.0, gt=0)
    api_retries: int = Field(default=3, ge=1)
    api_token: SecretStr | None = None
    database_path: Path = Path("stockrep.db")
    reports_dir: Path = Path("reports")
    web_read_token: SecretStr | None = None
    web_write_token: SecretStr | None = None


def load_settings(
    path: Path | None = None, environ: Mapping[str, str] = os.environ
) -> Settings:
    """既定値 → 設定のファイル → 環境変数 の順に重ね、型と範囲を確かめて返す。"""
    values: dict[str, Any] = {}
    if path is not None:
        values |= _read_toml(path)
    values |= _read_environ(environ)
    try:
        return Settings.model_validate(values)
    except ValidationError as e:
        msg = f"設定が正しくありません:\n{e}"
        raise SettingsError(msg) from e


def _read_toml(path: Path) -> dict[str, Any]:
    """設定のファイルを読み、表の名前と項目の名前を _ でつないだ名前の辞書にする。"""
    try:
        with path.open("rb") as f:
            data = tomllib.load(f)
    except (OSError, tomllib.TOMLDecodeError) as e:
        msg = f"設定のファイルを読めません: {path}（{e}）"
        raise SettingsError(msg) from e
    values: dict[str, Any] = {}
    for name, value in data.items():
        if isinstance(value, dict):
            values |= {f"{name}_{key}": item for key, item in value.items()}
        else:
            values[name] = value
    for name in sorted(values):
        if name.endswith("_token"):
            msg = (
                "トークンは設定のファイルに書かず、"
                f"環境変数 {ENV_PREFIX}{name.upper()} で渡してください: {path}"
            )
            raise SettingsError(msg)
    return values


def _read_environ(environ: Mapping[str, str]) -> dict[str, str]:
    """STOCKREP_ で始まる環境変数を、頭を外して小文字にした名前の辞書にする。"""
    return {
        key.removeprefix(ENV_PREFIX).lower(): value
        for key, value in environ.items()
        if key.startswith(ENV_PREFIX)
    }
