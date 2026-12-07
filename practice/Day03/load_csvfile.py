import csv


def main():
    result = solution("products.csv")
    print(result)


def solution(filename):
    products = []

    with open(filename, "r") as file:
        reader = csv.DictReader(file)

        for row in reader:
            try:
                product = row["product"]
                quantity = int(row["quantity"])
                price = float(row["price"])

                products.append({
                    "product": product,
                    "quantity": quantity,
                    "price": price
                })

            except ValueError:
                print("Skipping invalid row:", row)

    return products


if __name__ == "__main__":
    main()