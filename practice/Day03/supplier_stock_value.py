def main () :
    products = [
        
        {"name" : "Laptop" , "supplier" : "Dell" , "quantity" : 10 , "unit_price" : 50000 } ,
        {"name" : "Laptop" , "supplier" : "Apple" , "quantity" : 5 , "unit_price" : 80000 },
        {"name" : "Laptop" , "supplier" : "HP" , "quantity" : 12 , "unit_price" : 40000 },
        {"name" : "Monitor" , "supplier" : "Dell" , "quantity" : 30 , "unit_price" : 30000 },
        {"name" : "Monitor" , "supplier" : "HP" , "quantity" : 20 , "unit_price" : 20000 },
        {"name" : "Monitor" , "supplier" : "Apple" , "quantity" : 10 , "unit_price" : 40000 }
    ]

    result = solution(products)

    print(result)

def solution(products):
    supplier_totals = dict()

    for product in products :
        supplier = product["supplier"]
        name = product["name"]
        quantity = product["quantity"]
        unit_price = product["unit_price"]

        stock_value = quantity * unit_price

        if(supplier in supplier_totals):
            supplier_totals[supplier] += stock_value
        else :
            supplier_totals[supplier]  = stock_value

    return supplier_totals 





if __name__ == "__main__" :
    main()