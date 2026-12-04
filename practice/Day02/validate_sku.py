import re

def validate_sku(sku) :
    """we are validating whether a given sku is valid or not """

    if (len(sku) == 8 and sku[0:3].isupper() and sku[0:3].isalpha() and sku[3] == '-' and sku[4:8].isdigit()):
        return True
    else:
        return False 


def validate_sku_regex(sku):
    """Now we are taking a different appraoch and solving the same 
        problem of validating sku using regex """

    pattern = r"[A-Z]{3}-[0-9]{4}"

    if re.fullmatch(pattern,sku):
        return True 
    else :
        return False 


print("hello world")
print("Nevermind")