COUPONS = {"SAVE10": 10, "HALF": 50, "ALL": 120}


def discount_pct(code: str) -> int:
    return COUPONS.get(code.strip().upper(), 0)


def apply_discount(total_cents: int, pct: int) -> int:
    return max(0, total_cents - total_cents * pct // 100)
