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
    status: str = "open"  # open | paid | void
    payments: list[str] = field(default_factory=list)

    @property
    def total(self) -> int:
        return sum(qty * price for _, qty, price in self.lines)

    @property
    def balance(self) -> int:
        return self.total - self.paid + self.refunded


class InvoiceService:
    def __init__(self) -> None:
        self._invoices: dict[str, Invoice] = {}
        self._seq = 0
        self._idempotency: dict[tuple[str, str], int] = {}

    def create_invoice(self, tenant_id: str, customer: str, lines: list[tuple[str, int, int]]) -> Invoice:
        if not lines:
            raise BillingError("invoice needs at least one line")
        for sku, qty, price in lines:
            if qty <= 0 or price < 0:
                raise BillingError(f"invalid line {sku}")
        self._seq += 1
        inv = Invoice(id=f"inv_{self._seq}", tenant_id=tenant_id, customer=customer, lines=list(lines))
        self._invoices[inv.id] = inv
        return inv

    def get_invoice(self, tenant_id: str, invoice_id: str) -> Invoice:
        inv = self._invoices.get(invoice_id)
        if inv is None or inv.tenant_id != tenant_id:
            raise NotFound(invoice_id)
        return inv

    def list_invoices(self, tenant_id: str) -> list[Invoice]:
        return [i for i in self._invoices.values() if i.tenant_id == tenant_id]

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

    def export_csv(self, tenant_id: str) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["id", "customer", "total", "paid", "status"])
        for inv in self.list_invoices(tenant_id):
            w.writerow([inv.id, inv.customer, inv.total, inv.paid, inv.status])
        return buf.getvalue()
