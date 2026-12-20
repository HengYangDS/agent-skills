TAX_RATE = 0.08

def line_total(qty, unit_price):
    return qty * unit_price

def order_total(lines, discount_pct=0):
    subtotal = sum(line_total(q, p) for q, p in lines)
    return round(subtotal * (1 - discount_pct / 100), 2)
