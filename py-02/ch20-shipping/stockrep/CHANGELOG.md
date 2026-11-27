# 変更の記録

stockrep の版ごとの変更を、新しい版から順に書きます。版の番号は、セマンティック バージョニング（https://semver.org/lang/ja/）に従います。

## 0.2.0（2026-11-26）

### 足したもの

- 入口の関数 `read_inventory()`。CSV のファイルや記録の出どころを渡すと、品番ごとの在庫（`Inventory`）を返す。
- 型ヒントを同梱した（`py.typed`）。使う人の mypy が、stockrep の型ヒントで検査する。
- Web API と、それを動かす `stockrep serve`。使うには `stockrep[web]` で入れ、環境変数 `STOCKREP_WEB_READ_TOKEN`（読む）と `STOCKREP_WEB_WRITE_TOKEN`（読む・書く）にトークンを入れる。
- 設定 `reports_dir`（報告のフォルダ。既定は `reports`、環境変数は `STOCKREP_REPORTS_DIR`）。Web API の `GET /v1/reports/{name}` は、このフォルダの報告を返す。
- 例外 `DuplicateMovementError`（`StoreError` の子）。同じ id の記録を足そうとしたときに送出する。

### 変えたもの

- 内部の道具のモジュール `stockrep.tools` を、`stockrep._tools` に改めた。公開の API ではないが、import していたときは書き換えが要る。記録の名前も `stockrep._tools` に変わった。

### 非推奨にしたもの

- `totals()`・`low_stock()`・`report()`。呼ぶと `DeprecationWarning` を出す。1.0.0 で取り除く。代わりに `read_inventory()`（または `Inventory.from_movements()`）・`Inventory.below()`・`FORMATTERS["text"].format()` を使う。

### 直したもの

- `stockrep report -o` と `stockrep fetch -o` で、書く先のフォルダがないとき、トレースバックで止まっていた。知らせを出して、終了コード 1 で終わるようにした。

## 0.1.0

- 最初の版。
