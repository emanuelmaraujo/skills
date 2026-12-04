"""Order service for a small online shop (in-memory for this exercise)."""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import count


class OrderError(Exception):
    """Raised when an operation would break a business rule."""


@dataclass
class Store:
    stock: dict[str, int]
    prices: dict[str, int]  # cents per unit
    orders: dict[str, dict] = field(default_factory=dict)
    credits: dict[str, int] = field(default_factory=dict)  # customer -> cents credited back
    _ids: count = field(default_factory=lambda: count(1), repr=False)

    def place_order(self, order_id: str, customer: str, items: dict[str, int]) -> int:
        for sku, qty in items.items():
            if qty <= 0 or self.stock.get(sku, 0) < qty:
                raise OrderError(f"cannot sell {qty} x {sku}")
        for sku, qty in items.items():
            self.stock[sku] -= qty
        total = sum(self.prices[sku] * qty for sku, qty in items.items())
        self.orders[order_id] = {"customer": customer, "items": dict(items), "total": total, "status": "pending"}
        return total

    def handle_gateway_event(self, event: dict) -> dict:
        """Webhook entry point for the payment gateway.

        The gateway retries a delivery until it receives a 2xx answer, so the
        same event (same ``id``) may arrive more than once.
        """
        if event["type"] == "payment.succeeded":
            self.orders[event["order_id"]]["status"] = "paid"
            return {"status": 200}
        return {"status": 200}

    def refund(self, order_id: str, items: dict[str, int]) -> dict:
        """Ask the gateway to refund part of a paid order.

        Returns ``{"refund_id": str, "amount": int}``. The gateway later confirms
        with a ``refund.succeeded`` event carrying ``refund_id`` and ``amount``;
        the customer is credited when that confirmation arrives.
        """
        raise NotImplementedError("partial refunds are not implemented yet")
