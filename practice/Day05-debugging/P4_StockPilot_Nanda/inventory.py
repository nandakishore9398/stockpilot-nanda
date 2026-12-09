"""StockPilot - mini inventory module (Day 5 Debugging Drill).

Run the demo:   python inventory.py
Run the tests:  python -m pytest -v
"""
import csv

GST_RATE = 0.18


class InsufficientStockError(Exception):
    """Raised when there is not enough stock."""


class Product:
    def __init__(self, sku, name, unit_price, qty, reorder_level, supplier):
        self.sku = sku
        self.name = name
        self.unit_price = unit_price
        self.qty = qty
        self.reorder_level = reorder_level
        self.supplier = supplier


def needs_reorder(qty, reorder_level):
    """True when qty is AT or BELOW the reorder level."""
    return qty <= reorder_level
#fixed the reorder condition from < to <=


def stock_value(qty, unit_price):
    """Value of the stock INCLUDING 18% GST, rounded to 2 decimals."""
    return round(qty * unit_price )+ round(qty * unit_price * GST_RATE, 2)
#fixed the caluculation by adding gst after calculation to the total amount

def is_valid_sku(sku):
    """Format ABC-1234: 3 capital letters, a dash, 4 digits."""
    if len(sku) != 8:
        return False
    letters = sku[:3]
    dash = sku[3]
    digits = sku[4:]
    return letters.isalpha() and letters.isupper() and dash == "-" and digits.isdigit()
#fixed to pattern check by starting the slice index from 5 to 4 

def order_discount(total):
    """10% off from Rs 50,000, 5% off from Rs 20,000, otherwise no discount."""
    if total >= 20000 and total <= 49999:
        return total * 0.95
    elif total >= 50000:
        return total * 0.90
    return total
#fixed the slab of counting discount by adding another if condition using and

class Inventory:
    def __init__(self):
        self.products = {}
        self.movements = []   # (sku, change, reason): +qty for stock in, -qty for stock out

    def add_product(self, product):
        self.products[product.sku] = product

    def add_stock(self, sku, qty, reason="purchase"):
        if qty <= 0:
                    raise ValueError("qty must be positive")
        self.products[sku].qty += qty
        self.movements.append((sku, qty, reason))

    def remove_stock(self, sku, qty, reason="sale"):
        product = self.products[sku]
        if qty > product.qty:
            raise InsufficientStockError(f"Only {product.qty} left of {sku}")
        product.qty -= qty
        self.movements.append((sku, -qty, reason))
#added negative symbol to the qunatity so that it will show as sold or stock out 

    def low_stock(self):
        return [p.sku for p in self.products.values() if needs_reorder(p.qty, p.reorder_level)]

    def place_order(self, items):
        """items = [(sku, qty), ...]. All-or-nothing: if ANY item is short, NO stock changes."""
        total = 0
        for sku, qty in items :
            if qty > self.products[sku].qty :
                raise InsufficientStockError("Insufficent Stock")
        for sku, qty in items:
            self.remove_stock(sku, qty, "order")
            total += qty * self.products[sku].unit_price
        return order_discount(total)
#added another loop to check whether all the products listed are available to purchase maintaing atomicity

    def top_ordered(self, n=5):
        """SKUs ordered the most, most-ordered first."""
        counts = {}
        for sku, change, reason in self.movements:
            if reason == "order":
                counts[sku] = counts.get(sku, 0) + abs(change)
        return sorted(counts, key=counts.get , reverse = True )[:n]
#added another parameter to sorted which is reverse to sort the values in descending order
    def load_csv(self, path):
        """Load products from CSV. Bad rows are skipped. Returns the number of bad rows."""
        bad_rows = 0
        with open(path, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                try:
                    product = Product(row["sku"], row["name"], float(row["unit_price"]),
                                      int(row["qty"]), int(row["reorder_level"]), row["supplier"])
                except (KeyError ,ValueError):
                    bad_rows += 1
                    continue
                self.add_product(product)
        return bad_rows
#added value Error to the except block to handel rows containing invalid numeric values 

def main():
    inv = Inventory()
    inv.add_product(Product("MOU-1001", "Wireless Mouse", 500.0, 40, 10, "TechSupply"))
    inv.add_product(Product("KEY-2002", "Keyboard", 1500.0, 10, 10, "TechSupply"))
    inv.add_product(Product("MON-3003", "Monitor", 12000.0, 5, 2, "ViewMax"))

    print("Low stock:", inv.low_stock())
    print("Stock value of mice incl. GST: Rs", stock_value(40, 500.0))
    total = inv.place_order([("MON-3003", 5), ("MOU-1001", 2)])
    print("Order total after discount: Rs", total)
    print("Last movement:", inv.movements[-1])
    print("SKU 'ABC-X234' valid?", is_valid_sku("ABC-X234"))


if __name__ == "__main__":
    main()
