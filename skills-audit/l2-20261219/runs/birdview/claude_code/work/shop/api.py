from shop.orders import order_total

def quote(lines, discount):
    return {'total': order_total(lines, discount)}
