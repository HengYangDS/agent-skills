from shop.pricing import apply_discount
from shop.store import save_order

def line_total(qty, unit_price):
    return qty * unit_price

def order_total(lines, discount_pct=0):
    return apply_discount(sum(line_total(q, p) for q, p in lines), discount_pct)

def place_order(customer, lines, discount_pct=0):
    order = {'customer': customer, 'total': order_total(lines, discount_pct)}
    save_order(order)
    return order
