def main ():
    orders = [
    "Gpu","Laptop","Mouse","Laptop","Keyboard", "Gpu","Mouse","Laptop",
    "Monitor","Mouse","Laptop","Keyboard", "Gpu", "Mouse","Headphones",
    "Keyboard","Gpu","Mouse","Monitor","Laptop" , "Gpu", "Gpu"
    ]

    result = solution(orders)
    print(result)


def solution(orders):
    freq = {}
    for order in orders :
        # if order in freq :
        #     freq[order] +=1
        # else :
        #     freq[order] = 1 
        freq[order] = freq.get(order , 0) + 1

    sorted_freq = sorted(freq.items(),
                        key = lambda item : item[1],
                        reverse = True) 

    return sorted_freq[:5]


if __name__ == "__main__":
    main()
