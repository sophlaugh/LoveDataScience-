def line_cost(quantity, unit_cents):
    if quantity < 0 or unit_cents < 0:
        raise ValueError("Use nonnegative quantities and prices")
    return quantity * unit_cents

items = [
    {"name": "Seeds", "qty": 8, "cents": 250},
    {"name": "Pots", "qty": 6, "cents": 300},
    {"name": "Soil", "qty": 3, "cents": 800},
]
total = 0
for item in items:
    subtotal = line_cost(item["qty"], item["cents"])
    total += subtotal
    print(item["name"], subtotal, "cents")
print("Total:", total, "cents")
assert total == 6200
