"""The coupons of the shop."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Coupon:
    code: str
    kind: str
    value: int

    def apply(self, total):
        if self.kind == "percent":
            return total - total * self.value // 100
        return max(0, total - self.value)


COUPONS = [
    Coupon("MINUS20", "fixed", 2000),
    Coupon("MINUS5", "fixed", 500),
    Coupon("SAVE10", "percent", 10),
    Coupon("HALF", "percent", 50),
]


def find_coupons(codes):
    """Return the coupons for the codes in the order in which they are applied."""
    unknown = set(codes) - {coupon.code for coupon in COUPONS}
    if unknown:
        raise ValueError(f"Unknown coupon: {', '.join(sorted(unknown))}")
    found = [coupon for coupon in COUPONS if coupon.code in codes]
    return sorted(found, key=lambda coupon: coupon.kind != "percent")
