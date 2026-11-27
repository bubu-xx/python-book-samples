# warikan

割り勘の1人分の金額とおつりを計算するコマンドです。

    uv run warikan 合計金額（円） 人数 [--unit 集める単位（円）] [--help]

例：10,000 円を3人で、100 円単位で集める

    uv run warikan 10000 3 --unit 100

人数に 0 を渡すと、エラーを表示して終わります。

## テスト

    uv run pytest
