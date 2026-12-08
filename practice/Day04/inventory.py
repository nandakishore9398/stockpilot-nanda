from exceptions import InsufficientStockError 
class Inventory:
    def __init__(self):
        self.products = {}

    def add_product(self, product):
        if product.quantity <= 0:
            print("Invalid quantity")
            return

        if product.product_id in self.products:
            print("Product already exists")
            return

        self.products[product.product_id] = product
        print("Product added successfully")

    def remove_stock(self, product_id, quantity):
        product = self.find_product_byid(product_id)

        if product is None:
            print("No such item.")
            return

        if quantity <= 0:
            print("Invalid quantity")
            return

        if product.quantity < quantity:
            raise InsufficientStockError("Item unavailable at the required quantity")

        product.quantity -= quantity
        print("Stock removed successfully")

    def add_stock(self, product_id, quantity):
        product = self.find_product_byid(product_id)

        if product is None:
            return

        if quantity <= 0:
            print("invalid Quantity")
            return

        product.quantity += quantity
        print("Stock added successfully")

    def view_products(self):
        if not self.products :
            print("No Products Found")
            return None 
        for product in self.products.values() :
            print(f"name :{product.name} , product_id :{product.product_id} , quantity : {product.quantity} , price : {product.price}")

    def find_product_byid(self, product_id):
        if product_id in self.products:
            return self.products[product_id]

        return None
