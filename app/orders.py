def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    # Split every line first, then build the orders
    parts = [line.split(",") for line in lines]
    orders = []
    for fields in parts:
        # Unpacking fails with ValueError if a line has too few (or too many) values
        order_id, item, qty, price = fields
        orders.append({
            "id": int(order_id),
            "item": item,
            "qty": int(qty),
            "price": float(price),
        })
    return orders


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
