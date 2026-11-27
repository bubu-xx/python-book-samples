import os
from warikan.core import split_bill


def make_table(total, names, paid=[]):
    per = split_bill(total, len(names))
    table = {}
    for name in names:
        if name in paid:
            table[name] = 0
        else:
            table[name] = per
    return table
