def stock_value(qty , unit_price) :
    """ to caluculate the whole stock value including the 18 % gst on the whole stock value """
    base_price = qty * unit_price 
    final_price = (base_price + (base_price * 0.18) ) 
    return final_price 

