stock = {"牛乳": 3, "パン": 0, "卵": 0}
for name in stock:
    if stock[name] == 0:
        del stock[name]
