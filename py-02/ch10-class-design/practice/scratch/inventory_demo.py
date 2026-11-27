from stockrep import Inventory

inventory = Inventory({"MD-1002": 9, "MD-1001": 10})
print(inventory)
print(len(inventory), "MD-1001" in inventory, list(inventory))
print(inventory["MD-1001"], inventory.below(10))
print(inventory == Inventory({"MD-1001": 10, "MD-1002": 9}))
print(inventory.get("MD-9999", 0))
