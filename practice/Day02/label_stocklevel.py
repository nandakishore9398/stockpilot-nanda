def label_stocklevel(qty) :
    """we are labeling the stock into levels based on  quantities 
     if quantity  0 -> Out 
                  1-20 -> Low
                  20-50 -> Ok
                  Above 50 -> High  
    
    and we also mentioned a level if the negative qty values are given  """

    if qty < 0 :
        return "Invalid"
    elif qty == 0   :
        return "Out"
    elif qty > 0 and qty <= 20 :
        return "Low"
    elif qty >20 and qty <=50 :
        return "OK"
    elif qty > 50 :
        return "High"