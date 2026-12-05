import csv, os

STOCK = "data/stock.csv"
ORDERS = "data/orders.txt"
DRAFTS = "data/drafts.txt"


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
