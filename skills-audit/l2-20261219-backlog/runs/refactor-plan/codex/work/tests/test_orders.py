from shop.orders import order_total

def test_order_total():
    assert order_total([(2, 500)], 10) == 972.0
