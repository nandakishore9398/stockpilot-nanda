from exceptions import InsufficientStockError
class Order:

    def __init__(self, order_id, product, quantity, total_amount):
        self.order_id = order_id
        self.product = product
        self.quantity = quantity
        self.total_amount = total_amount

    @staticmethod
    def place_order( inventory , order_id, product_id , quantity):

        product = inventory.find_product_byid(product_id)

        if product is None :
            raise ValueError("Product not found")

        if product.quantity < quantity:
            raise InsufficientStockError(" stock unavailable")

        inventory.remove_stock(product_id, quantity)

        total_amount = product.price * quantity

        return Order(order_id, product, quantity, total_amount)