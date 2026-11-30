import annotationlib


def restock(item: Item) -> Item:
    return item


print(annotationlib.get_annotations(restock, format=annotationlib.Format.STRING))
try:
    print(annotationlib.get_annotations(restock))
except NameError as e:
    print("NameError:", e)


class Item:
    pass


print(annotationlib.get_annotations(restock))
