"""US core, non-apparel, non-dangerous goods. 2026-10-15 to 2027-01-14."""
import json
from decimal import Decimal as D, ROUND_HALF_UP
from math import ceil, prod
from pathlib import Path

CARD = json.loads((Path(__file__).resolve().parents[1] / "data/us_peak_2026.json")
                  .read_text(), parse_float=D, parse_int=D)


def quote(price, size, weight):
    """Validated USD, inches, pounds. Return None outside the supported tiers."""
    a, b, c = sorted(size, reverse=True)
    col = 0 if price < 10 else 1 if price <= 50 else 2
    dim = prod(size) / D(139)
    billed = max(weight, dim)
    if a <= 15 and b <= 12 and c <= D(".75") and weight <= 1:
        tier, billed = "Small standard", weight
        base = CARD["small"][ceil(weight * 8) - 1][col]
    elif a <= 18 and b <= 14 and c <= 8 and billed <= 20:
        tier = "Large standard"
        steps = ceil(billed * 4)
        base = CARD["large"][min(steps, 13) - 1][col] + D(".08") * max(0, steps - 12)
    else:
        billed = max(weight, a * max(2, b) * max(2, c) / D(139))
        if a > 59 or b > 33 or c > 33 or a + 2 * (b + c) > 130 or billed > 50:
            return None
        small = a <= 37 and b <= 28 and c <= 20
        tier = "Small bulky" if small else "Large bulky"
        base = CARD["bulky"][0 if small else 1][col] + D(".38") * (ceil(billed) - 1)
    fee = (base * (1 + CARD["surcharge"])).quantize(D(".01"), rounding=ROUND_HALF_UP)
    return dict(tier=tier, billable_lb=billed, base=base, surcharge=fee - base, fee=fee)
