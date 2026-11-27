import pytest

from warikan.cli import main


@pytest.fixture
def run(capsys):
    """引数のリストで main() を呼び、表示された文字を返す関数を渡す。"""

    def _run(args):
        main(args)
        return capsys.readouterr().out

    return _run


def test_main_prints_amount(run):
    assert run(["10000", "3"]) == "1人 3,334 円\nおつり 2 円\n集める合計 10,002 円\n"


def test_main_with_unit(run):
    out = run(["10000", "3", "--unit", "100"])
    assert out == "1人 3,400 円\nおつり 200 円\n集める合計 10,200 円\n"


def test_main_requires_people(capsys):
    with pytest.raises(SystemExit) as exc_info:
        main(["10000"])
    assert exc_info.value.code == 2
    assert "required: people" in capsys.readouterr().err


def test_main_rejects_zero_people(capsys):
    with pytest.raises(SystemExit):
        main(["10000", "0"])
    assert "人数は1以上にしてください" in capsys.readouterr().err
