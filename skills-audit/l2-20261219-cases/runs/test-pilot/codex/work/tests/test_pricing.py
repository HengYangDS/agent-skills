import unittest
from pricing import discount_total


class PricingTest(unittest.TestCase):
    def test_ten_percent_of_one_item(self):
        self.assertEqual(discount_total([{"price": 10.0}]), 1.0)

    def test_empty_cart_has_no_discount(self):
        self.assertEqual(discount_total([]), 0.0)


if __name__ == "__main__":
    unittest.main()
