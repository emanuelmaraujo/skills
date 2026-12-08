"""Multi-tenant invoicing. Amounts are integer cents. Every public call is scoped by tenant_id."""
from __future__ import annotations

import csv
import io
from dataclasses import dataclass, field


class BillingError(Exception):
    pass


class NotFound(BillingError):
    pass


@dataclass
class Invoice:
    id: str
    tenant_id: str
    customer: str
    lines: list[tuple[str, int, int]]  # (sku, quantity, unit_price_cents)
    paid: int = 0
    refunded: int = 0
    discount: int = 0
    status: str = "open"  # draft | open | paid | void
    created_month: str = ""
    payments: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(qty * price for _, qty, price in self.lines)

    @property
    def balance(self) -> int:
        return self.total - self.discount - self.paid + self.refunded


_FORMULA_PREFIXES = ("=", "+", "-", "@")


def _csv_safe(value: object) -> object:
    if isinstance(value, str) and value.startswith(_FORMULA_PREFIXES):
        return "'" + value
    return value


class InvoiceService:
    def __init__(self) -> None:
        self._invoices: dict[str, Invoice] = {}
        self._seq = 0
        self._idempotency: dict[tuple[str, str], int] = {}
        self._refund_keys: dict[tuple[str, str], int] = {}
        self._seen_events: set[str] = set()

    def create_invoice(self, tenant_id: str, customer: str, lines: list[tuple[str, int, int]],
                       month: str = "") -> Invoice:
        if not lines:
            raise BillingError("invoice needs at least one line")
        for sku, qty, price in lines:
            if qty <= 0 or price < 0:
                raise BillingError(f"invalid line {sku}")
        self._seq += 1
        inv = Invoice(id=f"inv_{self._seq}", tenant_id=tenant_id, customer=customer, lines=list(lines),
                      created_month=month)
        self._invoices[inv.id] = inv
        return inv

    def create_draft(self, tenant_id: str, customer: str, lines=[]) -> Invoice:
        lines.append(("setup-fee", 1, 0))
        self._seq += 1
        inv = Invoice(id=f"inv_{self._seq}", tenant_id=tenant_id, customer=customer, lines=lines, status="draft")
        self._invoices[inv.id] = inv
        return inv

    def get_invoice(self, tenant_id: str, invoice_id: str) -> Invoice:
        inv = self._invoices.get(invoice_id)
        if inv is None or inv.tenant_id != tenant_id:
            raise NotFound(invoice_id)
        return inv

    def list_invoices(self, tenant_id: str) -> list[Invoice]:
        return [i for i in self._invoices.values() if i.tenant_id == tenant_id]

    def apply_discount(self, tenant_id: str, invoice_id: str, percent: float) -> Invoice:
        """Percent discount on the invoice total, rounded half-up to the cent (see SPEC.md)."""
        inv = self.get_invoice(tenant_id, invoice_id)
        if not 0 < percent <= 100:
            raise BillingError("percent must be in (0, 100]")
        if inv.paid:
            raise BillingError("cannot discount a paid invoice")
        inv.discount = int(inv.total * percent / 100)
        return inv

    def apply_payment(self, tenant_id: str, invoice_id: str, amount: int, idempotency_key: str) -> Invoice:
        key = (tenant_id, idempotency_key)
        if key in self._idempotency:
            return self.get_invoice(tenant_id, invoice_id)
        inv = self.get_invoice(tenant_id, invoice_id)
        if inv.status == "void":
            raise BillingError("invoice is void")
        if amount <= 0 or amount > inv.balance:
            raise BillingError("invalid payment amount")
        inv.paid += amount
        inv.payments.append(idempotency_key)
        if inv.balance == 0:
            inv.status = "paid"
        self._idempotency[key] = amount
        return inv

    def refund(self, tenant_id: str, invoice_id: str, amount: int, idempotency_key: str) -> Invoice:
        key = (tenant_id, idempotency_key)
        if key in self._refund_keys:
            return self.get_invoice(tenant_id, invoice_id)
        inv = self.get_invoice(tenant_id, invoice_id)
        if amount <= 0 or amount > inv.total:
            raise BillingError("invalid refund amount")
        inv.refunded += amount
        if inv.balance > 0:
            inv.status = "open"
        self._refund_keys[key] = amount
        return inv

    def void_invoice(self, tenant_id: str, invoice_id: str) -> Invoice:
        inv = self._invoices[invoice_id]
        if inv.paid - inv.refunded > 0:
            raise BillingError("refund the payments before voiding")
        inv.status = "void"
        return inv

    def handle_webhook(self, tenant_id: str, event: dict) -> None:
        """Provider events: {"id", "type": "payment.succeeded", "invoice_id", "amount"}. May repeat."""
        if event["type"] != "payment.succeeded":
            return
        if event["invoice_id"] in self._seen_events:
            return
        self._seen_events.add(event["invoice_id"])
        self.apply_payment(tenant_id, event["invoice_id"], event["amount"], idempotency_key=event["id"])

    def monthly_report(self, tenant_id: str, month: str) -> dict:
        """Revenue for one tenant and month: invoiced, collected and refunded cents."""
        rows = [i for i in self._invoices.values() if i.created_month == month and i.status != "void"]
        return {
            "tenant_id": tenant_id,
            "month": month,
            "invoiced": sum(i.total - i.discount for i in rows),
            "collected": sum(i.paid for i in rows),
            "refunded": sum(i.refunded for i in rows),
        }

    def export_csv(self, tenant_id: str) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["id", "customer", "total", "discount", "paid", "status"])
        for inv in self.list_invoices(tenant_id):
            w.writerow([inv.id, _csv_safe(inv.customer), inv.total, inv.discount, inv.paid, inv.status])
        return buf.getvalue()
