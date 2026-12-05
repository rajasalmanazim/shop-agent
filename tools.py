import csv, os

STOCK = "data/stock.csv"
ORDERS = "data/orders.txt"
DRAFTS = "data/drafts.txt"

import csv, os

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data")
STOCK = os.path.join(DATA, "stock.csv")
ORDERS = os.path.join(DATA, "orders.txt")
DRAFTS = os.path.join(DATA, "drafts.txt")


def ensure_data():
    os.makedirs(DATA, exist_ok=True)
    if not os.path.exists(STOCK):
        with open(STOCK, "w") as f:
            f.write("item,stock,price\nmilk,20,250\nbread,5,120\n"
                    "eggs_dozen,0,380\nrice_1kg,12,300\n")
    if not os.path.exists(ORDERS):
        with open(ORDERS, "w") as f:
            f.write("Order 1 from Ali (03001234567): 2 milk, 1 bread\n"
                    "Order 2 from Sara (03111234567): 3 eggs_dozen, 2 rice_1kg\n")


ensure_data()

def read_orders():
    return open(ORDERS).read()


def check_stock(item):
    for r in csv.DictReader(open(STOCK)):
        if r["item"] == item:
            return f'{item}: stock={r["stock"]}, price={r["price"]}'
    return f"{item}: not found"


def save_draft(customer, message):
    with open(DRAFTS, "a") as f:
        f.write(f"To {customer}:\n{message}\n---\n")
    return "Draft saved."


def update_stock(item, quantity):
    rows = list(csv.DictReader(open(STOCK)))
    for r in rows:
        if r["item"] == item:
            r["stock"] = str(max(0, int(r["stock"]) - int(quantity)))
    with open(STOCK, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["item", "stock", "price"])
        w.writeheader()
        w.writerows(rows)
    return f"Stock reduced for {item} by {quantity}."


TOOLS = {
    "read_orders": read_orders,
    "check_stock": check_stock,
    "save_draft": save_draft,
    "update_stock": update_stock,
}
NEEDS_APPROVAL = {"save_draft", "update_stock"}
