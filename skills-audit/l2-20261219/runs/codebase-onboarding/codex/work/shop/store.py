ORDERS = []

def save_order(order):
    ORDERS.append(order)
    return len(ORDERS) - 1
