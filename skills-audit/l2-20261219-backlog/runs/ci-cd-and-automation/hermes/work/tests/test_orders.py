from shop.orders import line_total


def test_line_total():
    assert line_total(2, 3) == 6
