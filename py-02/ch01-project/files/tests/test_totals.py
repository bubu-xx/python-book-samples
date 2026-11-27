from stockrep import totals


def test_out_is_subtracted():
    rows = [
        {"sku": "MD-1001", "kind": "in", "quantity": "10"},
        {"sku": "MD-1001", "kind": "out", "quantity": "3"},
    ]
    assert totals(rows) == {"MD-1001": 7}
