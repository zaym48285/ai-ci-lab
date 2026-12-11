def parse_orders(lines):
    """Turn lines like "1,pen,10,1.50" into a list of dicts
    with keys id, item, qty, price (correct types)."""
    # A generator splits one line at a time (nothing extra held in memory) and the
    # list comprehension builds the dicts faster than a loop with append().
    # Unpacking fails with ValueError if a line has too few (or too many) values.
    rows = (line.split(",") for line in lines)
    return [
        {"id": int(order_id), "item": item, "qty": int(qty), "price": float(price)}
        for order_id, item, qty, price in rows
    ]


def order_total(order):
    """Return qty * price rounded to 2 decimals."""
    return round(order["qty"] * order["price"], 2)
