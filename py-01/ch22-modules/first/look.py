import wari
from wari import split_bill

print(type(wari))
print(wari.__name__)
print([name for name in dir(wari) if not name.startswith("_")])
print(split_bill is wari.split_bill)
