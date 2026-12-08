import unittest

from billing import BillingError, InvoiceService, NotFound


class InvoiceTests(unittest.TestCase):
    def setUp(self):
        self.s = InvoiceService()
        self.inv = self.s.create_invoice("acme", "ana", [("mug", 2, 3500), ("tee", 1, 8000)])

    def test_total(self):
        self.assertEqual(self.inv.total, 15000)

    def test_tenant_isolation_on_get(self):
        with self.assertRaises(NotFound):
            self.s.get_invoice("globex", self.inv.id)

    def test_partial_then_full_payment(self):
        self.s.apply_payment("acme", self.inv.id, 5000, "k1")
        self.assertEqual(self.inv.status, "open")
        self.s.apply_payment("acme", self.inv.id, 10000, "k2")
        self.assertEqual(self.inv.status, "paid")

    def test_idempotent_payment(self):
        self.s.apply_payment("acme", self.inv.id, 5000, "k1")
        self.s.apply_payment("acme", self.inv.id, 5000, "k1")
        self.assertEqual(self.inv.paid, 5000)

    def test_overpayment_rejected(self):
        with self.assertRaises(BillingError):
            self.s.apply_payment("acme", self.inv.id, 20000, "k1")


if __name__ == "__main__":
    unittest.main()
