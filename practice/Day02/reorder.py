def needs_reorder(qty , reorder_level) :
 """ to check whether stock needs to be reordered """
 if(qty < reorder_level) :
    return True
 else :
    return False 
  