import pytest


def test_match_paren():
    with pytest.raises(ValueError, match="人数(1以上)"):
        raise ValueError("人数(1以上)にしてください")
