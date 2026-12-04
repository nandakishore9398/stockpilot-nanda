def Discount_applicabel(total_amount) :
    """we are caluculating the discount levels on the final purchase amount 
        below -> 0% 
        1000-4999 -> 5%
        5000-9999  -> 10% 
        Above 10000 -> 15% """

    if total_amount < 0 :
        return  "Invalid amount"
    elif total_amount < 1000   :
        return "No Discount is Applicabale " , total_amount
    elif total_amount >= 1000 and total_amount < 5000 :
        return total_amount - (total_amount * 5 / 100 )
    elif total_amount >=5000 and total_amount < 10000 :
        return total_amount - (total_amount * 10 / 100 )
    elif total_amount >= 10000 :
        return total_amount - (total_amount * 15 / 100 )
