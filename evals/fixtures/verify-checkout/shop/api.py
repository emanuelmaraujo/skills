import itertools

from shop.pricing import COUPONS, apply_discount

_orders: dict[int, dict] = {}
_by_key: dict[str, int] = {}
_ids = itertools.count(1)


def checkout(body: dict) -> dict:
    """Create an order from a cart total and an optional coupon."""
    key = body.get("idempotency_key")
    if key and key in _by_key and body.get("coupon"):
        return _orders[_by_key[key]]
    pct = COUPONS.get(body.get("coupon") or "", 0)
    order = {"id": next(_ids), "total_cents": apply_discount(int(body["total_cents"]), pct)}
    _orders[order["id"]] = order
    if key:
        _by_key[key] = order["id"]
    return order
