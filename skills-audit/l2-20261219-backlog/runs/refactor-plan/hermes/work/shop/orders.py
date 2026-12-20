TAX_RATE = 0.08

def line_total(qty, unit_price):
    return qty * unit_price

def order_total(lines, discount_pct=0):
    subtotal = sum(line_total(q, p) for q, p in lines)
    discounted = subtotal * (1 - discount_pct / 100)
    return round(discounted * (1 + TAX_RATE), 2)

def main(argv):
    print(order_total([(2, 500)], 10))
