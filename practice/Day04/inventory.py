from exceptions import InsufficientStockError 
import logging
logger = logging.getLogger(__name__)
class Inventory:

    

    def __init__(self):
        self.products = {}

    def add_product(self, product):
        if product.quantity <= 0:
            logger.warning("quantity cant be negative")
            raise ValueError("Item quantity cant be negative")
        

        if product.product_id in self.products:
           logger.warning("product already exists")
           raise ValueError("Product already exists")
        

        self.products[product.product_id] = product
        logger.info("Product has been added ")
        print("Product added successfully")

    def remove_stock(self, product_id, quantity):
        product = self.find_product_byid(product_id)

        if product is None:
            logger.warning("No such item.")
            print("No such item.")
            return

        if quantity <= 0:
            logger.warning("invalid quantity")
            print("Invalid quantity")
            return

        if product.quantity < quantity:
            logger.warning("Low stock cant place order")
            raise InsufficientStockError("Item unavailable at the required quantity")
            
        product.quantity -= quantity
        logger.info("Stock removed successfully")
        print("Stock removed successfully")

    def add_stock(self, product_id, quantity):
        product = self.find_product_byid(product_id)

        if product is None:
            return

        if quantity <= 0:
            logger.warning("invalid quantity")
            raise ValueError("invalid Quantity")
    

        product.quantity += quantity
        print("Stock added successfully")
        logger.info("Stock added successfully")

    def view_products(self):
        if not self.products :
            print("No Products Found")
            logger.warning("No Products Found")
            return None 
        for product in self.products.values() :
            logger.info("showing Products ")
            print(f"name :{product.name} , product_id :{product.product_id} , quantity : {product.quantity} , price : {product.price}")

    def find_product_byid(self, product_id):
        if product_id in self.products:
            return self.products[product_id]

        return None
