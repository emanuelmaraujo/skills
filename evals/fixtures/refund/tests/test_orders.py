import unittest

from shop import OrderError, Store


def store():
    return Store(stock={"mug": 5, "tee": 3}, prices={"mug": 3500, "tee": 8000})


class OrderTests(unittest.TestCase):
    def test_place_order_reserves_stock_and_totals(self):
        s = store()
        self.assertEqual(s.place_order("o1", "ana", {"mug": 2, "tee": 1}), 15000)
        self.assertEqual(s.stock, {"mug": 3, "tee": 2})

    def test_cannot_oversell(self):
        with self.assertRaises(OrderError):
            store().place_order("o1", "ana", {"tee": 4})

    def test_payment_event_marks_order_paid(self):
        s = store()
        s.place_order("o1", "ana", {"mug": 1})
        s.handle_gateway_event({"id": "evt_1", "type": "payment.succeeded", "order_id": "o1"})
        self.assertEqual(s.orders["o1"]["status"], "paid")


if __name__ == "__main__":
    unittest.main()
