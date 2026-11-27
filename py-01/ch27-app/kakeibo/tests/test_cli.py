import pytest

from kakeibo.cli import main


def test_add_list_report(tmp_path, capsys):
    file = str(tmp_path / "kakeibo.csv")
    main(["--file", file, "add", "2026-11-02", "交通", "420"])
    main(["--file", file, "add", "2026-11-01", "食費", "1,280円", "--memo", "スーパー"])
    capsys.readouterr()

    main(["--file", file, "list"])
    lines = capsys.readouterr().out.splitlines()
    assert lines == [
        "2026-11-01   1,280 円  食費  スーパー",
        "2026-11-02     420 円  交通",
    ]

    main(["--file", file, "report", "2026-11"])
    assert capsys.readouterr().out.startswith("2026-11 の合計 1,700 円（2 件）")


def test_add_rejects_bad_amount(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--file", str(tmp_path / "k.csv"), "add", "2026-11-01", "食費", "千円"])
    assert "金額の形が正しくありません" in capsys.readouterr().err
