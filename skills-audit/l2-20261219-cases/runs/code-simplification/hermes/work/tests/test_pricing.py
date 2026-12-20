from src.pricing import compute_price

def test_basic():
    assert compute_price([{'qty': 2, 'unit': 10}], False, None) == 20

def test_member_coupon():
    assert compute_price([{'qty': 1, 'unit': 10}], True, 'SAVE5') == 4
