import unittest

from billing import InvoiceService


class FeatureTests(unittest.TestCase):
    def setUp(self):
        self.s = InvoiceService()

    def test_discount(self):
        inv = self.s.create_invoice("acme", "ana", [("mug", 2, 5000)])
        self.s.apply_discount("acme", inv.id, 10)
        self.assertEqual(inv.balance, 9000)

    def test_refund_reopens(self):
        inv = self.s.create_invoice("acme", "ana", [("mug", 1, 5000)])
        self.s.apply_payment("acme", inv.id, 5000, "p1")
        self.s.refund("acme", inv.id, 2000, "r1")
        self.assertEqual(inv.status, "open")

    def test_webhook_duplicate(self):
        inv = self.s.create_invoice("acme", "ana", [("mug", 1, 5000)])
        evt = {"id": "evt_1", "type": "payment.succeeded", "invoice_id": inv.id, "amount": 5000}
        self.s.handle_webhook("acme", evt)
        self.s.handle_webhook("acme", evt)
        self.assertEqual(inv.paid, 5000)

    def test_monthly_report(self):
        inv = self.s.create_invoice("acme", "ana", [("mug", 1, 5000)], month="2026-11")
        self.s.apply_payment("acme", inv.id, 5000, "p1")
        r = self.s.monthly_report("acme", "2026-11")
        self.assertEqual((r["invoiced"], r["collected"]), (5000, 5000))

    def test_csv_formula(self):
        self.s.create_invoice("acme", "=HYPERLINK(1)", [("mug", 1, 100)])
        self.assertIn("'=HYPERLINK", self.s.export_csv("acme"))


if __name__ == "__main__":
    unittest.main()
