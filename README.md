# python-book-samples

Python の本に載せたサンプルコードです。本の中にも全文を載せています。ここにあるのは、本の原稿から書き出した同じものです。

| フォルダ | 本 |
|---|---|
| `py-01/` | 初心者から中級者になる Python 入門 |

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
| 3章 値と変数、計算 | `ch03-values/` | `warikan.py` |
| 4章 文字を扱う | `ch04-strings/` | `receipt.py` |
| 5章 条件で分ける | `ch05-conditions/` | `bath.py`、`greet.py` |
| 6章 繰り返す | `ch06-loops/` | `register.py` |
| 7章 まとめて扱う（リスト、辞書、タプル、集合） | `ch07-collections/` | `memo.py` |
| 8章 関数にまとめる | `ch08-functions/` | `bath.py` |
| 9章 エラーを読んで直す、AI に聞いて確かめる | `ch09-errors-ai/` | `average.py`、`colon.py`、`total.py`、`answers/`（`report.py`） |
| 10章 ファイルを読み書きする | `ch10-files/` | `vocab.py` |
| 11章 日付と時刻を扱う | `ch11-datetime/` | `loans.py` |
| 12章 決まった形の文字を探す（正規表現） | `ch12-regex/` | `inquiries.py`、`inquiries.txt` |
| 13章 人が作った部品を使う | `ch13-packages/` | `calendar.py`、`kaimono/`（13章を終えた時点のプロジェクト）、`answers/`（`vocab/`） |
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
| 27章 小さなアプリを仕上げる | `ch27-app/` | `kakeibo/`（27章を終えた時点のプロジェクト） |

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

**`practice/`**：プロジェクトのフォルダの同じ道に写してから、本と同じコマンドで試します。試したら消します（残すと、テストの数や検査の結果が本と変わります）。

## 動かした版

Linux で、次の版を使って確かめました。

- Python 3.15.2：すべての `.py` を読み込めること（構文。わざと文法を誤った例を除く）。本に実行結果を載せたファイルは、本と同じ入力で実行して、本と同じ結果になること。
- uv 0.13.8・pytest 9.2.0・Ruff 0.17.5：プロジェクトのテストの数と検査の結果、本文の `uv run` のコマンドの結果が、本と同じになること。`practice/` のファイルも、プロジェクトに写して、本と同じ結果になること。
- Tcl/Tk 9.0：26章の画面のプログラムが、エラーなく起動すること。

ファイルの場所や日時のように、パソコンや実行のたびに変わる表示は、本と違うことがあります。本は Windows 11 と macOS で使うことを前提にしていて、OS によって違うところは本で説明しています。

## 注意

- コードとデータに出てくる人・店・会社・商品の名前は、すべて架空です。
- 14章の `release_dates.py` は、PyPI にインターネットで問い合わせます。
- Python は Python Software Foundation の商標または登録商標です。本とこのリポジトリは、Python Software Foundation とは関係がありません。

## ライセンス

MIT License（`LICENSE` を参照）。
