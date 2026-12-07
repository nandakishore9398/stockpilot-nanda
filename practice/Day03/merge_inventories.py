def main () :
    warehouse_a = {
    "Laptop": 10,
    "Mouse": 20,
    "Keyboard": 15,
    "Monitor": 5,
    "Printer": 8
    }
    warehouse_b = {
    "Laptop": 5,
    "Mouse": 10,
    "Monitor": 10,
    "Headphones": 8,
    "Webcam": 12
    }

    result = solution(warehouse_a , warehouse_b)
    print(result)



def solution(warehouse_a, warehouse_b) :
    temp = warehouse_a.copy()
    for key , value in warehouse_b.items() :
        if key in temp :
            temp[key] += value
        else :
            temp[key] = value 

    return temp 



if __name__ == "__main__":
    main()