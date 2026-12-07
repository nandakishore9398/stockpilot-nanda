def main ():
    products = [
        {"name" : "Laptop" , "supplier" : "Hp" , "quantity" : 15 , "reorder_level" : 10 , "unit_price" : 50000},
        {"name" : "Laptop" , "supplier" : "Dell" , "quantity" : 9 , "reorder_level" : 10 , "unit_price" : 60000},
        {"name" : "Laptop" , "supplier" : "Apple" , "quantity" : 4 , "reorder_level" : 5 , "unit_price" : 80000},
        {"name" : "Laptop" , "supplier" : "Lenovo" , "quantity" : 20 , "reorder_level" : 20 , "unit_price" : 40000},
    ]

    result = solution(products)
    print(result)

def solution(products):
    reorder_list = [

        product for product in products if product["quanit"]

    ]

    

    for product in products :
        supplier = product["supplier"]
        quantity = product["quantity"]
        reorder_level = product["reorder_level"]

        if reorder_level >= quantity :
            reorder_list.append(supplier)


    return reorder_list


if __name__ == "__main__" :
    main()