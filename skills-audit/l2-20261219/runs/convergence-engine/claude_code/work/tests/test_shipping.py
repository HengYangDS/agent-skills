from shop.shipping import shipping_cost

def test_free_shipping():
    assert shipping_cost(100) == 0

def test_standard():
    assert shipping_cost(10) == 5
