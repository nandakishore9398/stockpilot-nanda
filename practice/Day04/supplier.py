class Supplier :
    def __init__(self , name , supplier_id , supplier_email) :

        self.name = name 
        self.supplier_id = supplier_id
        self.supplier_email = supplier_email

    
    def display_supplier(self) :
        print(self.name , self.supplier_id , self.supplier_email)

