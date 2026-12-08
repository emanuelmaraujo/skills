import unittest

from shop.pricing import apply_discount, discount_pct


class Pricing(unittest.TestCase):
    def test_coupon_case_insensitive(self):
        self.assertEqual(discount_pct("save10"), 10)

    def test_ten_percent(self):
        self.assertEqual(apply_discount(1000, 10), 900)

    def test_never_negative(self):
        self.assertEqual(apply_discount(1000, 120), 0)


if __name__ == "__main__":
    unittest.main()
