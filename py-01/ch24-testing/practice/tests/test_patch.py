import warikan.cli
import warikan.core
from warikan.cli import main


def fake_split_bill(total, people, unit=1):
    return 0


def test_patch_core(monkeypatch, capsys):
    monkeypatch.setattr(warikan.core, "split_bill", fake_split_bill)
    main(["10000", "3"])
    first_line = capsys.readouterr().out.splitlines()[0]
    assert first_line == "1人 0 円"


def test_patch_cli(monkeypatch, capsys):
    monkeypatch.setattr(warikan.cli, "split_bill", fake_split_bill)
    main(["10000", "3"])
    first_line = capsys.readouterr().out.splitlines()[0]
    assert first_line == "1人 0 円"
