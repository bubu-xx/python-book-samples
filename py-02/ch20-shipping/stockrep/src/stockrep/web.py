"""在庫の記録を HTTP で読み書きする Web API。使うには stockrep[web] を入れる。"""

import datetime as dt
import hmac
import logging
import re
from importlib.metadata import version
from pathlib import Path
from typing import Annotated, Any

from fastapi import (
    APIRouter,
    Depends,
    FastAPI,
    HTTPException,
    Query,
    Request,
    Response,
    status,
)
from fastapi import Path as PathParam
from fastapi.responses import JSONResponse, PlainTextResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, Field, SecretStr, field_validator

from stockrep.errors import DuplicateMovementError, SettingsError, StoreError
from stockrep.inventory import Inventory, by_warehouse
from stockrep.models import WAREHOUSES, Kind, Movement
from stockrep.settings import ENV_PREFIX, Settings, load_settings
from stockrep.store import Keyed, MovementStore

logger = logging.getLogger(__name__)

SKU = r"^MD-\d{4}$"
MOVEMENT_ID = r"^[A-Za-z0-9-]{1,40}$"
REPORT_NAME = r"^[\w-]+\.txt$"


class StockItem(BaseModel):
    """品番1つの在庫。"""

    sku: str
    quantity: int


class InventoryOut(BaseModel):
    """ある日の在庫。"""

    until: dt.date | None
    warehouse: str | None
    items: list[StockItem]


class MovementBody(BaseModel):
    """入出庫の記録1件。足すときも、返すときも、この形。"""

    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=MOVEMENT_ID)
    date: dt.date
    sku: str = Field(pattern=SKU)
    warehouse: str
    kind: Kind
    quantity: int = Field(gt=0)

    @field_validator("warehouse")
    @classmethod
    def known_warehouse(cls, value: str) -> str:
        if value not in WAREHOUSES:
            msg = f"知らない倉庫です: {value}"
            raise ValueError(msg)
        return value

    @classmethod
    def from_keyed(cls, record: Keyed) -> MovementBody:
        record_id, m = record
        return cls(
            id=record_id,
            date=m.date,
            sku=m.sku,
            warehouse=m.warehouse,
            kind=m.kind,
            quantity=m.quantity,
        )

    def to_movement(self) -> Movement:
        return Movement(self.date, self.sku, self.warehouse, self.kind, self.quantity)


class MovementList(BaseModel):
    """記録の一覧の1ページ。続きがあれば、next に次のページの URL が入る。"""

    items: list[MovementBody]
    next: str | None


class Problem(BaseModel):
    """誤りの知らせ。"""

    detail: str


def get_settings(request: Request) -> Settings:
    settings: Settings = request.app.state.settings
    return settings


SettingsDep = Annotated[Settings, Depends(get_settings)]
Credentials = Annotated[
    HTTPAuthorizationCredentials | None, Depends(HTTPBearer(auto_error=False))
]


def can_read(settings: SettingsDep, credentials: Credentials) -> None:
    """読む API の守り。読むトークンか、書くトークンがあれば通す。"""
    token = None if credentials is None else credentials.credentials
    if _matches(token, settings.web_read_token):
        return
    if _matches(token, settings.web_write_token):
        return
    raise _unauthorized()


def can_write(settings: SettingsDep, credentials: Credentials) -> None:
    """書く API の守り。書くトークンだけを通し、読むトークンは 403 にする。"""
    token = None if credentials is None else credentials.credentials
    if _matches(token, settings.web_write_token):
        return
    if _matches(token, settings.web_read_token):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN, "このトークンでは記録を足せません"
        )
    raise _unauthorized()


def _matches(token: str | None, secret: SecretStr | None) -> bool:
    """token が secret と同じか。比べる時間から中身を推し量られないように比べる。"""
    if token is None or secret is None:
        return False
    return hmac.compare_digest(token.encode(), secret.get_secret_value().encode())


def _unauthorized() -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "トークンがないか、正しくありません",
        headers={"WWW-Authenticate": "Bearer"},
    )


def open_store(settings: Settings) -> MovementStore:
    """記録のデータベースを開く。開いたスレッドの中で使い、with で閉じる。"""
    return MovementStore(settings.database_path, create=False)


def report_path(base: Path, name: str) -> Path:
    """報告のフォルダ base の中の、名前が name のファイルのパスを返す。

    名前が REPORT_NAME の形でないか、本当のパスが base の外なら ValueError。
    """
    msg = f"報告の名前として使えません: {name!r}"
    if re.fullmatch(REPORT_NAME, name) is None:
        raise ValueError(msg)
    root = base.resolve()
    path = (root / name).resolve()
    if not path.is_relative_to(root):
        raise ValueError(msg)
    return path


READ = [Depends(can_read)]
WRITE = [Depends(can_write)]
NOT_FOUND: dict[int | str, dict[str, Any]] = {404: {"model": Problem}}
router = APIRouter(prefix="/v1", responses={401: {"model": Problem}})


@router.get("/inventory", dependencies=READ)
def show_inventory(
    settings: SettingsDep, until: dt.date | None = None, warehouse: str | None = None
) -> InventoryOut:
    """品番ごとの在庫を返す。until を省くと、すべての記録で数える。"""
    if warehouse is not None and warehouse not in WAREHOUSES:
        msg = f"知らない倉庫です: {warehouse}"
        raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, msg)
    with open_store(settings) as store:
        if warehouse is None:
            inventory = Inventory.from_movements(store.movements(), until)
        else:
            per_warehouse = by_warehouse(store.movements(), until)
            inventory = per_warehouse.get(warehouse, Inventory())
    items = [StockItem(sku=sku, quantity=qty) for sku, qty in inventory.items()]
    return InventoryOut(until=until, warehouse=warehouse, items=items)


@router.get("/inventory/{sku}", dependencies=READ, responses=NOT_FOUND)
def show_stock(
    sku: Annotated[str, PathParam(pattern=SKU)],
    settings: SettingsDep,
    until: dt.date | None = None,
) -> StockItem:
    """品番1つの在庫を返す。記録のない品番は 404。"""
    with open_store(settings) as store:
        inventory = Inventory.from_movements(store.movements(), until)
    if sku not in inventory:
        raise HTTPException(status.HTTP_404_NOT_FOUND, f"記録のない品番です: {sku}")
    return StockItem(sku=sku, quantity=inventory[sku])


@router.get("/movements", dependencies=READ)
def list_movements(
    settings: SettingsDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    after: Annotated[str | None, Query(pattern=MOVEMENT_ID)] = None,
) -> MovementList:
    """記録を日付の順（同じ日は id の順）に limit 件ずつ返す。続きは next の URL で取る。"""
    with open_store(settings) as store:
        try:
            records = store.page(after=after, limit=limit + 1)
        except ValueError as e:
            raise HTTPException(status.HTTP_422_UNPROCESSABLE_CONTENT, str(e)) from e
    items = [MovementBody.from_keyed(record) for record in records[:limit]]
    next_url = None
    if len(records) > limit:
        next_url = f"/v1/movements?limit={limit}&after={items[-1].id}"
    return MovementList(items=items, next=next_url)


@router.post(
    "/movements",
    dependencies=WRITE,
    status_code=status.HTTP_201_CREATED,
    responses={403: {"model": Problem}, 409: {"model": Problem}},
)
def add_movement(
    body: MovementBody, settings: SettingsDep, response: Response
) -> MovementBody:
    """入出庫の記録を1件足す。同じ id の記録がすでにあれば 409。"""
    with open_store(settings) as store:
        try:
            store.add(body.id, body.to_movement())
        except DuplicateMovementError as e:
            raise HTTPException(status.HTTP_409_CONFLICT, str(e)) from e
    response.headers["Location"] = f"/v1/movements/{body.id}"
    return body


@router.get("/movements/{movement_id}", dependencies=READ, responses=NOT_FOUND)
def show_movement(
    movement_id: Annotated[str, PathParam(pattern=MOVEMENT_ID)], settings: SettingsDep
) -> MovementBody:
    """入出庫の記録を1件返す。"""
    with open_store(settings) as store:
        m = store.get(movement_id)
    if m is None:
        raise HTTPException(
            status.HTTP_404_NOT_FOUND, f"記録がありません: {movement_id}"
        )
    return MovementBody.from_keyed((movement_id, m))


@router.get(
    "/reports/{name}",
    dependencies=READ,
    response_class=PlainTextResponse,
    responses=NOT_FOUND,
)
def show_report(
    name: Annotated[str, PathParam(pattern=REPORT_NAME)], settings: SettingsDep
) -> str:
    """stockrep report -o で報告のフォルダに書いた報告を、文字のまま返す。"""
    missing = HTTPException(status.HTTP_404_NOT_FOUND, f"報告がありません: {name}")
    try:
        path = report_path(settings.reports_dir, name)
    except ValueError as e:
        raise missing from e
    if not path.is_file():
        raise missing
    return path.read_text(encoding="utf-8")


async def store_failed(request: Request, exc: Exception) -> JSONResponse:
    """データベースを使えないときのレスポンス。中の事情（パスなど）は、記録にだけ書く。"""
    logger.error("データベースを使えません: %s", exc)
    body = {"detail": "記録のデータベースを使えません"}
    return JSONResponse(body, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


def create_app(settings: Settings | None = None) -> FastAPI:
    """Web API のアプリケーションを作る。settings を省くと、環境変数から読む。

    読むトークンと書くトークンのどちらかがなければ SettingsError。起動する前に、
    データベースを開けること（なければ作る）を確かめる。
    """
    if settings is None:
        settings = load_settings()
    if settings.web_read_token is None or settings.web_write_token is None:
        msg = (
            f"Web API には、環境変数 {ENV_PREFIX}WEB_READ_TOKEN と"
            f" {ENV_PREFIX}WEB_WRITE_TOKEN が要ります"
        )
        raise SettingsError(msg)
    MovementStore(settings.database_path).close()
    app = FastAPI(
        title="stockrep",
        version=version("stockrep"),
        description="みどり商会の在庫の記録を読み書きする API",
    )
    app.state.settings = settings
    app.include_router(router)
    app.add_exception_handler(StoreError, store_failed)
    return app
