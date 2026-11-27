from stockrep import low_stock, totals


def test_out_is_subtracted() -> None:
    rows = [
        {"sku": "MD-1001", "kind": "in", "quantity": "10"},
        {"sku": "MD-1001", "kind": "out", "quantity": "3"},
    ]
    assert totals(rows) == {"MD-1001": 7}


def test_low_stock_is_below_threshold() -> None:
    stock = {"MD-1001": 10, "MD-1002": 9, "MD-1003": 3}
    assert low_stock(stock, 10) == ["MD-1002", "MD-1003"]
