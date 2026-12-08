class Product :
    def __init__(self,name,product_id,price,quantity):
        self.name = name 
        self.product_id = product_id
        self.price=price
        self.quantity = quantity

    def display_details(self):
        print(self.name , self.product_id , self.price , self.quantity)
