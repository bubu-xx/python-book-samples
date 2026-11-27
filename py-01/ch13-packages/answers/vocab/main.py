from rich.console import Console
from rich.table import Table

words = {"apple": "りんご", "borrow": "借りる", "certain": "確かな"}

table = Table(title="単語帳")
table.add_column("単語")
table.add_column("意味")
for word, meaning in words.items():
    table.add_row(word, meaning)

Console().print(table)
