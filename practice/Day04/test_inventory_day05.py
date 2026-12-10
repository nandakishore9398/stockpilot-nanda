from inventory import Inventory
from product import Product
from order import Order
from exceptions import InsufficientStockError
import pytest

@pytest.fixture
def inventory():
    return Inventory()

@pytest.fixture
def product():
    product = Product("Laptop" , 101 , 50000 , 10 )
    return product

def test_add_product(inventory , product): 
    inventory.add_product(product) 

    assert 101 in inventory.products
    assert inventory.products[101] == product

def test_remove_stock(inventory , product):
    inventory.add_product(product)
    inventory.remove_stock(101 , 5)

    assert inventory.products[101].quantity == 5

def test_add_stock(inventory , product):
    inventory.add_product(product)
    inventory.add_stock(101,15)
    assert inventory.products[101].quantity == 25

def test_add_product_zero(inventory):
    with pytest.raises(ValueError):
        inventory.add_product(Product("Laptop" , 101 , 50000 , 0 ))
    assert 101 not in inventory.products

def test_order_stock(inventory,product):
    inventory.add_product(product)
    Order.place_order(inventory , 201 , 101 , 10)
    assert 101 in inventory.products
    assert inventory.products[101].quantity == 0

def test_order_insufficient_stock(inventory, product):
    inventory.add_product(product)

    with pytest.raises(InsufficientStockError) :
        Order.place_order(inventory, 202, 101, 15)
        
    assert inventory.products[101].quantity == 10

def test_negative_quantity(inventory ) :
    with pytest.raises(ValueError):
        inventory.add_product(Product("Laptop" , 101 , 50000 , -10))

def test_wrong_type(inventory) :
    with pytest.raises(TypeError):
        inventory.add_product(Product("Laptop" , 101 , 50000, "five"))
    assert 101 not in inventory.products

def test_add_negative_stock(inventory,product):
    inventory.add_product(product) 
    with pytest.raises(ValueError):
        inventory.add_stock(101 ,-10)

def test_duplicate_product(inventory,product):
    inventory.add_product(product)
    with pytest.raises(ValueError):
        inventory.add_product(product)