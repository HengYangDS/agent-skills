from app.db import save_order, get_cart

def checkout(cart_id, user_id):
    cart = get_cart(cart_id)
    order = {'user_id': user_id, 'items': cart['items'], 'total': cart['total']}
    return save_order(order)
