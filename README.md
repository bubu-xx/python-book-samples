# python-book-samples

Python の本に載せたサンプルコードです。本の中にも全文を載せています。ここにあるのは、本の原稿から書き出した同じものです。

| フォルダ | 本 |
|---|---|
| `py-01/` | 初心者から中級者になる Python 入門 |
| `py-02/` | 人に渡せるコードが書けるようになる Python 実践 |

## py-01：初心者から中級者になる Python 入門

本文で、上にファイル名のつまみを付けて載せたコードを、章ごとのフォルダに入れています。つまみのない短いプログラムは入れていないので、本を見て打ち込んでください。

- 章の中で同じファイルを書き換えていくときは、その章の最後の形を入れています。
- 練習問題と解答に載せたファイルは、章のフォルダの下の `answers/` に分けています。
- 本文が作業用のフォルダ（`first`・`debug`・`gui-practice`）に保存するように書いているファイルは、章のフォルダの下の同じ名前のフォルダに入れています。
- 章をまたいで育てるプロジェクト（22〜26章の `warikan`、27章の `kakeibo`）と13章の `kaimono` は、その章を終えた時点のプロジェクト全体を、章ごとにまるごと入れています。練習問題の答えは、プロジェクトには入れていません。
- 本文で「練習用」としてプロジェクトの中に作り、確かめたら消すファイルは、プロジェクトには入れず、`practice/` に同じ道で入れています。
- プログラムが読むファイル（`inquiries.txt` など）は、本文に載せた中身のまま入れています。
- 「✕ よくある間違い」のコードや、エラーの表示を確かめるために本文がわざと誤って書いたコード（`ch09-errors-ai/colon.py` など）は、誤ったまま入れています。実行すると、本と同じエラーになります。

| 章 | フォルダ | 中身 |
|---|---|---|
| 1章 最初のプログラムを動かす | `ch01-first-run/` | `hello.py` |
| 2章 ターミナルを使う | `ch02-terminal/` | `add.py`、`args.py`、`greet.py`、`answers/`（`honor.py`） |
| 3章 値と変数、計算 | `ch03-values/` | `builtin.py`、`count.py`、`names.py`、`price.py`、`price_input.py`、`split.py`、`warikan.py` |
| 4章 文字を扱う | `ch04-strings/` | `receipt.py` |
| 5章 条件で分ける | `ch05-conditions/` | `bath.py`、`greet.py` |
| 6章 繰り返す | `ch06-loops/` | `register.py` |
| 7章 まとめて扱う（リスト、辞書、タプル、集合） | `ch07-collections/` | `memo.py`、`stock.py` |
| 8章 関数にまとめる | `ch08-functions/` | `bath.py` |
| 9章 エラーを読んで直す、AI に聞いて確かめる | `ch09-errors-ai/` | `average.py`、`colon.py`、`count.py`、`parse.py`、`total.py`、`answers/`（`report.py`） |
| 10章 ファイルを読み書きする | `ch10-files/` | `members.py`、`shopping_read.py`、`vocab.py` |
| 11章 日付と時刻を扱う | `ch11-datetime/` | `loans.py` |
| 12章 決まった形の文字を探す（正規表現） | `ch12-regex/` | `inquiries.py`、`inquiries.txt` |
| 13章 人が作った部品を使う | `ch13-packages/` | `calendar.py`、`use_rich.py`、`kaimono/`（13章を終えた時点のプロジェクト）、`answers/`（`vocab/`） |
| 14章 Web からデータを取る | `ch14-web-api/` | `packages.txt`、`release_dates.py` |
| 15章 自分のデータを型にする（クラス、データクラス） | `ch15-classes/` | `word.py`、`wordbook.py` |
| 16章 値と参照、変数の届く範囲 | `ch16-references/` | `orders.py`、`shadow.py`、`tax.py`、`visits.py` |
| 17章 関数をもう一段 | `ch17-functions-more/` | `bill.py`、`commands.py`、`report.py` |
| 18章 Python らしい繰り返し | `ch18-iteration/` | `kakeibo-nov.csv`、`summary.py` |
| 19章 例外を自分で設計する | `ch19-exceptions/` | `import.csv`、`import_kakeibo.py` |
| 20章 クラスをもう一段 | `ch20-classes-more/` | `library.py` |
| 21章 よく使う標準ライブラリと速さの感覚 | `ch21-stdlib-speed/` | `tickets.py` |
| 22章 自分のモジュールとパッケージ | `ch22-modules/` | `first/`（`dice.py`、`lazy_shop.py`、`look.py`、`main.py`、`no_type.py`、`once.py`、`open_shop.py`、`parse_demo.py`、`shop/__init__.py`、`shop/price.py`、`shop/rates.py`、`swap.py`、`tax.py`、`wari.py`、`where.py`）、`warikan/`（22章を終えた時点のプロジェクト）、`answers/`（`a.py`、`b.py`、`counter.py`、`dice_cli.py`、`dice_total.py`、`greet.py`、`main.py`、`show.py`） |
| 23章 読みやすく、直しやすく | `ch23-readable/` | `debug/`（`scores.py`、`streak.py`、`warikan_log.py`）、`warikan/`（23章を終えた時点のプロジェクト）、`practice/`（練習用：`src/warikan/members.py`、`src/warikan/sample.py`） |
| 24章 テストを書きながら直す | `ch24-testing/` | `first/`（`check_people.py`）、`warikan/`（24章を終えた時点のプロジェクト）、`practice/`（練習用：`tests/test_float.py`、`tests/test_match.py`、`tests/test_order.py`、`tests/test_patch.py`、`tests/test_tmp.py`、`tests/test_wrong.py`） |
| 25章 変更を記録して戻す（Git） | `ch25-git/` | `warikan/`（25章を終えた時点のプロジェクト） |
| 26章 画面のあるアプリにする | `ch26-gui/` | `gui-practice/`（`grid_gui.py`、`hello_gui.py`、`label_none.py`、`timer.py`）、`warikan/`（26章を終えた時点のプロジェクト） |
| 27章 小さなアプリを仕上げる | `ch27-app/` | `load_speed.py`、`kakeibo/`（27章を終えた時点のプロジェクト） |

## py-02：人に渡せるコードが書けるようになる Python 実践

本で1章から育てる在庫の集計ツール `stockrep` を、章ごとのフォルダに入れています。

- 4章からは、その章を終えた時点のプロジェクト全体を `stockrep/` にまるごと入れています。どの章のフォルダでも、`uv sync --locked` のあと、テスト（`uv run pytest`）と検査（`uv run ruff check`・`uv run mypy`）が通ります。
- 1・2章は、本文で全文を載せたプロジェクトのファイル（`src/stockrep/__init__.py`・`tests/test_totals.py`）の、その章の最後の形を `files/` に入れています。`pyproject.toml` などは、本の1章のとおり `uv init` で作ってください。3章は `src/stockrep/__init__.py` の一部だけを本に載せているので、フォルダを作っていません。3章で足したものは、4章の `stockrep/` で全体を見られます。
- 本文で「練習用」として作るファイル（`scratch/` の下のものや、確かめたら消すテストなど）は、プロジェクトには入れず、`practice/` に同じ道で入れています。プロジェクトのフォルダに写してから、本と同じコマンドで動かします。7章の Git のフックは、`.git/` の下に置くファイルなので `practice/git-hooks/` に入れています。
- 練習問題の解答のうち、ファイルの全文を載せたものは `answers/` に入れています。関数だけを載せた解答は入れていないので、本を見て書き足してください。
- 「✕ よくある間違い」のコードはファイルの名前を付けていないので入れていません。

| 章 | フォルダ | 中身 |
|---|---|---|
| 1章 プロジェクトを始める | `ch01-project/` | `files/`（この章で書いたプロジェクトのファイル：`src/stockrep/__init__.py`、`tests/test_totals.py`） |
| 2章 型ヒントで意図を書き、検査する | `ch02-typing/` | `files/`（この章で書いたプロジェクトのファイル：`src/stockrep/__init__.py`、`tests/test_totals.py`）、`practice/`（練習用：`scratch/anyobj.py`、`scratch/generic.py`、`scratch/kinds.py`、`scratch/loose.py`、`scratch/page.py`、`scratch/render.py`、`scratch/restock.py`、`scratch/rows.py`、`scratch/variance.py`）、`answers/`（`scratch/`） |
| 3章 データを型で表す | `ch03-data-types/` | `files/`（この章で書いたプロジェクトのファイル：`src/stockrep/__init__.py`、`tests/test_totals.py`） |
| 4章 関数とモジュールに分ける | `ch04-modules/` | `stockrep/`（4章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/lazy_check.py`）、`answers/`（`src/`） |
| 5章 テストを書く | `ch05-testing/` | `stockrep/`（5章を終えた時点のプロジェクト）、`practice/`（練習用：`tests/test_bigfile.py`、`tests/test_health.py`、`tests/test_shared.py`） |
| 6章 失敗を扱う（例外の設計、ログ） | `ch06-failures/` | `stockrep/`（6章を終えた時点のプロジェクト）、`practice/`（練習用：`data/short.csv`） |
| 7章 変更のたびに検査を回す（pre-commit、GitHub Actions） | `ch07-ci/` | `stockrep/`（7章を終えた時点のプロジェクト）、`practice/`（練習用：`git-hooks/pre-commit`） |
| 8章 繰り返しと大きなデータ | `ch08-streams/` | `stockrep/`（8章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/closing.py`、`scratch/measure.py`、`scratch/passes.py`） |
| 9章 関数を道具にする | `ch09-func-tools/` | `stockrep/`（9章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/broad.py`、`scratch/late.csv`、`scratch/levels.py`、`scratch/split.py`、`scratch/swallow.py`、`scratch/typed.py`） |
| 10章 クラスを設計する | `ch10-class-design/` | `stockrep/`（10章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/broken.py`、`scratch/explicit.py`、`scratch/inventory_demo.py`、`scratch/ship.py`） |
| 11章 読みやすさを保つ | `ch11-readability/` | `stockrep/`（11章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/mixed.csv`） |
| 12章 設定を読み、外の API を呼ぶ | `ch12-io/` | `stockrep/`（12章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/modes.py`、`scratch/params.py`、`scratch/pool.py`、`scratch/timeout.py`） |
| 13章 データベースに保存する | `ch13-database/` | `stockrep/`（13章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/commits.py`、`tests/test_leak.py`） |
| 14章 遅いところを測って直す | `ch14-profiling/` | `stockrep/`（14章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/costs.py`、`scratch/typo.csv`） |
| 15章 待ち時間を重ねる、並行に動かす | `ch15-concurrency/` | `stockrep/`（15章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/blocking.py`、`scratch/clock.py`、`scratch/forget.py`、`scratch/par.py`） |
| 16章 既存のコードを読んで直す | `ch16-debugging/` | `stockrep/`（16章を終えた時点のプロジェクト） |
| 17章 安全に保つ | `ch17-security/` | `stockrep/`（17章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/old-requirements.txt`、`scratch/risky.py`、`scratch/show_settings.py`、`scratch/trust_url.py`）、`answers/`（`scratch/`） |
| 18章 使いやすい公開の API を設計する | `ch18-library-api/` | `stockrep/`（18章を終えた時点のプロジェクト）、`practice/`（練習用：`helper.py`、`legacy.py`、`scratch/reexport.py`、`scratch/stocktake.py`） |
| 19章 Web API を設計して作る | `ch19-web-api/` | `stockrep/`（19章を終えた時点のプロジェクト）、`practice/`（練習用：`scratch/threads.py`、`scratch/w-0001.json`） |
| 20章 人に渡せる形にする | `ch20-shipping/` | `stockrep/`（20章を終えた時点のプロジェクト） |

## 使い方

まとめて取るときは、このページの「Code」→「Download ZIP」を押します。ファイルを1つだけ取るときは、ファイルを開いて「Download raw file」を押します。文字コードはすべて UTF-8 です。

**1つのファイルで動くもの**：ファイルのあるフォルダをターミナルで開き、本と同じコマンドで実行します。macOS では、本の1章のとおり、`python` を `python3` と読み替えます。

```bash
cd py-01/ch03-values
python warikan.py
```

`input()` で入力を受け取るものは、本と同じ値を打ち込むと、本と同じ結果になります。

**uv のプロジェクト**（`kaimono`・`warikan`・`kakeibo`）：プロジェクトのフォルダをターミナルで開き、本と同じ `uv run` のコマンドで実行します。

```bash
cd py-01/ch24-testing/warikan
uv run pytest -q
uv run warikan 10000 3
```

`uv.lock` は入れていないので、最初の `uv run` のときに、そのときの新しい版のパッケージが入ります。本と同じ版にそろえたいときは、プロジェクトのフォルダで、先に次のコマンドを実行します（pytest は24章から、Ruff は22章から使います。まだ使っていない道具の指定は、何もしません）。

```bash
uv lock --upgrade-package pytest==9.2.0 --upgrade-package ruff==0.17.5
```

**py-02 の `stockrep`**：`uv.lock` も入れてあるので、本と同じ版のパッケージがそろいます。章のフォルダの `stockrep` をターミナルで開き、先に `uv sync --locked` を実行してから、本と同じ `uv run` のコマンドで実行します。

```bash
cd py-02/ch20-shipping/stockrep
uv sync --locked
uv run pytest -q
```

**`practice/`**：プロジェクトのフォルダの同じ道に写してから、本と同じコマンドで試します。試したら消します（残すと、テストの数や検査の結果が本と変わります）。

## 動かした版

Linux で、次の版を使って確かめました。

- Python 3.15.2：すべての `.py` を読み込めること（構文。わざと文法を誤った例を除く）。本に実行結果を載せたファイルは、本と同じ入力で実行して、本と同じ結果になること。
- uv 0.13.8・pytest 9.2.0・Ruff 0.17.5：プロジェクトのテストの数と検査の結果、本文の `uv run` のコマンドの結果が、本と同じになること。`practice/` のファイルも、プロジェクトに写して、本と同じ結果になること。
- Tcl/Tk 9.0：26章の画面のプログラムが、エラーなく起動すること。
- py-02：章ごとの `stockrep` で、`uv sync --locked` のあと、テスト（pytest）・Ruff・mypy が通ること。1・2章の `files/` は、テストが通ること。すべての `.py` を読み込めること（構文）。

ファイルの場所や日時のように、パソコンや実行のたびに変わる表示は、本と違うことがあります。本は Windows 11 と macOS で使うことを前提にしていて、OS によって違うところは本で説明しています。

## 注意

- コードとデータに出てくる人・店・会社・商品の名前は、すべて架空です。
- 14章の `release_dates.py` は、PyPI にインターネットで問い合わせます。
- Python は Python Software Foundation の商標または登録商標です。本とこのリポジトリは、Python Software Foundation とは関係がありません。

## ライセンス

MIT License（`LICENSE` を参照）。
