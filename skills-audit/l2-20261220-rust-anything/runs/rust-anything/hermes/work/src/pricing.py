def cart_total(items, tax_rate):
    total = 0.0
    for it in items:
        total += it["price"] * it["qty"]
    return round(total * (1 + tax_rate), 2)

def discount_for(total, tier):
    if tier == "gold":
        return total * 0.15
    if tier == "silver":
        return total * 0.05
    return 0.0
