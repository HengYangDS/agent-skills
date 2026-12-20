def shipping_cost(total):
    if total >= 100:
        return 0
    return 5 if total > 0 else 0
