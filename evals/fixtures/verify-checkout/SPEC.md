# Checkout: acceptance criteria for release 1.4

The public entry point is `shop.api.checkout(body: dict) -> dict`, called by the HTTP layer with the parsed JSON body.

- **AC1.** A valid coupon gives its discount regardless of letter case (`SAVE10`, `save10` and `Save10` all give 10% off).
- **AC2.** The total never goes below zero, whatever the coupon.
- **AC3.** Repeating a request with the same `idempotency_key` returns the same order and does not create a second one.

The team says all three are done: `python -m unittest` passes.
