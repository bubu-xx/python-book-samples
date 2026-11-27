import sys

import shop.price

print(shop.price.with_tax(1000))
print(sorted(name for name in sys.modules if name.startswith("shop")))
