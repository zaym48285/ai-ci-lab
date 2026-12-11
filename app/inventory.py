"""Simple stock keeping. stock is a dict like {"pen": 10, "book": 2}."""


def add_stock(stock, item, qty):
    """Add qty of item to stock and return the stock."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    stock[item] = stock.get(item, 0) + qty
    return stock


def remove_stock(stock, item, qty):
    """Take qty of item out of stock and return the stock.
    Raises ValueError if we hold less than qty (or none at all)."""
    if qty <= 0:
        raise ValueError("qty must be positive")
    held = stock.get(item, 0)
    if qty > held:
        raise ValueError(f"only {held} {item} in stock, cannot remove {qty}")
    stock[item] = held - qty
    return stock


def low_stock(stock, threshold):
    """Return the sorted names of items with less than threshold in stock."""
    return sorted(item for item, qty in stock.items() if qty < threshold)
