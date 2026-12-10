from exceptions import InsufficientStockError
from order import  Order
from product import Product
from inventory import Inventory
import logging

logging.basicConfig(
    filename="app.log" ,
    filemode= "a",
    level = logging.DEBUG ,
    format= "%(asctime)s - %(name)s - %(levelname)s - %(message)s" , 
    datefmt= "%d-%m-%Y %H:%M:%S"
)

logger = logging.getLogger(__name__)

logger.info("Inventory Management System has Started")
def display_menu():
    print("\n===== INVENTORY MANAGEMENT SYSTEM =====")
    print("1. Add Product")
    print("2. View Products")
    print("3. Add Stock")
    print("4. Remove Stock")
    print("5. Place Order")
    print("6. View Orders")
    print("7. Exit")


def main() :
    inventory = Inventory()
    orders = [] 
    while True :
        display_menu() 
        
        try :
            choice = int (input ("Enter Your choice "))
            match choice:
                case 1:
                    name = input("Enter the product name ")
                    product_id = int(input("Enter the product id"))
                    price = float(input("Enter the product price"))
                    quantity = int(input("Enter the Quantity"))

                    product = Product(name,product_id,price,quantity)
                    inventory.add_product(product)
                case 2:
                    inventory.view_products()
                case 3:
                    product_id = int(input("Enter the product id "))
                    quantity = int(input("Enter the quantity"))
                    inventory.add_stock(product_id,quantity)
                case 4:
                
                    product_id = int(input("Enter the product id "))
                    quantity = int(input("Enter the quantity"))
                    inventory.remove_stock(product_id,quantity)
                
                
                case 5:
                    product_id = int(input("Enter the product id"))
                    quantity = int(input("Enter the quantity"))
                    order_id = int(input("Enter the order_Id"))
                    result = Order.place_order(inventory , order_id , product_id , quantity)
                    orders.append(result)
                    print("order placed successfully")
                

                case 6:
                    if not orders :
                        print("no orders found")
                    else:
                        for order in orders:
                            print(f"order id : {order.order_id} , product name : {order.product.name} , quantity :{order.quantity} , total_amount :{order.total_amount}" )


                case 7:
                    print("Exited")
                    return
                case _:
                    print("Invalid Input ")
        except InsufficientStockError as error:
                print(f"Error : {error}")
        except ValueError as e :
                print(e)
                


if __name__ == "__main__" :
    main()