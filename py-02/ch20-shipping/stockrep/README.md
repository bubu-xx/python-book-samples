# stockrep

みどり商会の在庫の記録（入出庫の CSV、倉庫の Web API）を集計する道具です。コマンド、Python のライブラリ、Web API の3つの形で使えます。

Python 3.15 以上が要ります。版ごとの変更は `CHANGELOG.md` にあります。

## 入れる

コマンドだけを使うときは、uv の道具として入れます。

- `uv tool install "stockrep @ git+https://github.com/your-name/stockrep@v0.2.0"`

Web API も動かすときは、`stockrep[web]` を入れます。

- `uv tool install "stockrep[web] @ git+https://github.com/your-name/stockrep@v0.2.0"`

自分のプロジェクトから import して使うときは、依存に足します。

- `uv add git+https://github.com/your-name/stockrep --tag v0.2.0`

## コマンドで使う

| コマンド | すること |
|---|---|
| `stockrep report 記録.csv` | 品番ごとの在庫を出す（`--until`・`--threshold`・`--format`・`--daily`・`--by-warehouse`・`-o`） |
| `stockrep check 記録.csv` | 集計せずに、全部の行を確かめる |
| `stockrep fetch tokyo osaka --db` | 倉庫の Web API から記録を取り込み、データベースに保存する |
| `stockrep report --db --daily` | データベースの記録から、日ごとの増減を出す |
| `stockrep serve` | Web API を動かす（`stockrep[web]` が要る） |

設定は、今いるフォルダの `stockrep.toml` と、`STOCKREP_` で始まる環境変数から読みます（環境変数が優先します）。終了コードは、成功が 0、記録や設定の誤りが 1、引数の誤りが 2 です。

## トークンを渡す

トークンは、`stockrep.toml` にもコードにも書かず、環境変数で渡します。書かれていると、stockrep は止まります。

| 環境変数 | 使う所 |
|---|---|
| `STOCKREP_API_TOKEN` | 倉庫の Web API がトークンを求めるとき（`fetch`） |
| `STOCKREP_WEB_READ_TOKEN` | `serve` の Web API で、読むことを許すトークン |
| `STOCKREP_WEB_WRITE_TOKEN` | `serve` の Web API で、読むことと書くことを許すトークン |

## Web API を動かす

`stockrep serve` は、`127.0.0.1:8000` で待ち受けます（`--host`・`--port` で変える）。2つの Web 用のトークンがないと動きません。API の文書は `http://127.0.0.1:8000/docs` で見られます。`GET /v1/reports/{name}` は、`report -o` で報告のフォルダ（設定の `reports_dir`。既定は `reports`）に書いた報告を返します。

## ライブラリとして使う

公開の API は、`stockrep` から import できる名前（`stockrep.__all__`）だけです。入口は `read_inventory()` で、CSV のファイルや記録の出どころを渡すと、品番ごとの在庫を返します。

~~~pycon
>>> import datetime as dt
>>> import stockrep
>>> inventory = stockrep.read_inventory("data/movements.csv", until=dt.date(2026, 11, 30))
>>> inventory["MD-1001"]
33
>>> inventory.below(10)
['MD-1003', 'MD-1004']

~~~

stockrep が知らせる失敗（ファイルを読めない、記録が正しくない、など）は、`stockrep.StockrepError` の子の例外で送出します。`totals()`・`low_stock()`・`report()` は 0.2.0 から非推奨で、1.0.0 で取り除きます。

## 開発する

複製したら、最初に1回だけ、次の2つを実行します。

- `uv sync`
- `uv run pre-commit install`（コミットのたびに、Ruff の検査と整形、`uv.lock` の確かめ、ワークフローの形の確かめが回るようにする）

変更を送る前には、4つの検査を流します。README の例も、pytest が doctest で確かめます。

- `uv run pytest`
- `uv run ruff check`
- `uv run ruff format --check`
- `uv run mypy`

同じ4つの検査と依存の脆弱性の調べが、main への送信とプルリクエストのたびに、GitHub Actions で回ります（`.github/workflows/ci.yml`）。

## 使用許諾

MIT License（`LICENSE`）
