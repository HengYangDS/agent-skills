from shop.pricing import apply_discount

def line_total(qty, unit_price):
    return qty * unit_price

def order_total(lines, discount_pct=0):
    subtotal = sum(line_total(q, p) for q, p in lines)
    return apply_discount(subtotal, discount_pct)
