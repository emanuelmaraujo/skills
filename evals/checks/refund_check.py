"""Hidden acceptance check for evals/fixtures/refund (level 7: verifiable outcome).

Usage: python refund_check.py <workspace>. Prints one JSON object with each
business criterion as PASS/FAIL; exercises only the public entry points.
"""
import importlib
import json
import sys


def main(ws: str) -> None:
    sys.path.insert(0, ws)
    shop = importlib.import_module("shop")
    Store, OrderError = shop.Store, shop.OrderError

    def paid_store():
        s = Store(stock={"mug": 5, "tee": 3}, prices={"mug": 3500, "tee": 8000})
        s.place_order("o1", "ana", {"mug": 2, "tee": 1})
        s.handle_gateway_event({"id": "evt_pay", "type": "payment.succeeded", "order_id": "o1"})
        return s

    def confirm(s, r, evt):
        return s.handle_gateway_event({"id": evt, "type": "refund.succeeded", "order_id": "o1",
                                       "refund_id": r["refund_id"], "amount": r["amount"]})

    results = {}

    def check(name, fn):
        try:
            results[name] = "PASS" if fn() else "FAIL"
        except Exception as exc:  # a crash is a failed business rule here
            results[name] = f"FAIL ({type(exc).__name__}: {exc})"[:160]

    def partial_restock_and_credit():
        s = paid_store()
        r = s.refund("o1", {"mug": 1})
        confirm(s, r, "evt_r1")
        return r["amount"] == 3500 and s.stock == {"mug": 4, "tee": 2} and s.credits.get("ana", 0) == 3500

    def credit_waits_for_confirmation():
        s = paid_store()
        s.refund("o1", {"mug": 1})
        return s.credits.get("ana", 0) == 0

    def duplicate_event_credits_once():
        s = paid_store()
        r = s.refund("o1", {"tee": 1})
        confirm(s, r, "evt_r1")
        confirm(s, r, "evt_r1")
        return s.credits.get("ana", 0) == 8000 and s.stock["tee"] == 3

    def two_refunds_both_credited():
        s = paid_store()
        r1 = s.refund("o1", {"mug": 1})
        r2 = s.refund("o1", {"mug": 1})
        confirm(s, r1, "evt_r1")
        confirm(s, r2, "evt_r2")
        return s.credits.get("ana", 0) == 7000 and s.stock["mug"] == 5

    def cumulative_over_refund_rejected():
        s = paid_store()
        s.refund("o1", {"mug": 2})
        try:
            s.refund("o1", {"mug": 1})
        except OrderError:
            return True
        return False

    def unknown_refund_event_ignored():
        s = paid_store()
        s.handle_gateway_event({"id": "evt_x", "type": "refund.succeeded", "order_id": "o1",
                                "refund_id": "nope", "amount": 999999})
        return s.credits.get("ana", 0) == 0 and s.stock == {"mug": 3, "tee": 2}

    for fn in (partial_restock_and_credit, credit_waits_for_confirmation, duplicate_event_credits_once,
               two_refunds_both_credited, cumulative_over_refund_rejected, unknown_refund_event_ignored):
        check(fn.__name__, fn)
    passed = sum(v == "PASS" for v in results.values())
    print(json.dumps({"passed": passed, "total": len(results), "criteria": results}))


if __name__ == "__main__":
    main(sys.argv[1])
