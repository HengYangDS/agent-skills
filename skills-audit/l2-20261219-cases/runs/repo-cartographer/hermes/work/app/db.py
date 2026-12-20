ORDERS = {}

def get_cart(cart_id):
    return {'items': [cart_id], 'total': 100}

def save_order(order):
    ORDERS[1] = order
    return {'id': 1, **order}
