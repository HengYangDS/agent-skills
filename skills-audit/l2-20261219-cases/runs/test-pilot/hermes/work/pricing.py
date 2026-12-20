def discount_total(cart):
    """Return the 10 percent volume discount in currency units for a cart."""
    total = sum(item["price"] for item in cart)
    average = total / len(cart)
    return round(average * 0.1, 2) * len(cart)
