# stockrep

みどり商会の在庫の記録を集計する道具です。

## 使う

倉庫の Web API から記録を取り込んでデータベースに保存し、日ごとの増減を見ます。

- `uv run stockrep fetch tokyo osaka --db`
- `uv run stockrep report --db --daily`

倉庫の Web API がトークンを求めるときは、環境変数 `STOCKREP_API_TOKEN` に入れて渡します。トークンは `stockrep.toml` にもコードにも書きません。

## 開発する

複製したら、最初に1回だけ、次の2つを実行します。

- `uv sync`
- `uv run pre-commit install`（コミットのたびに、Ruff の検査と整形、`uv.lock` の確かめ、ワークフローの形の確かめが回るようにする）

変更を送る前には、4つの検査を流します。

- `uv run pytest`
- `uv run ruff check`
- `uv run ruff format --check`
- `uv run mypy`

同じ4つの検査が、main への送信とプルリクエストのたびに、GitHub Actions で Linux・Windows・macOS の3つで回ります（`.github/workflows/ci.yml`）。
