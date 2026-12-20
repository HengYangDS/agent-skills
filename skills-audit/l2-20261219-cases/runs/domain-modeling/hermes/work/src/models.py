class Cart:
    items = []
    def total(self): ...

class Order:
    id = None
    status = 'draft'
    def pay(self): ...

def checkout(cart):
    return Order(items=cart.items)
