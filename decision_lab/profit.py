"""Compare packaging designs for one SKU. All amounts in USD, rates in fractions."""
import argparse
import json
from decimal import Decimal, ROUND_CEILING
from itertools import permutations
from math import prod
from pathlib import Path

from .fba import quote

DEMO = Path(__file__).resolve().parents[1] / "data" / "packaging_demo.json"


def load(path=DEMO):
    return json.loads(Path(path).read_text(encoding="utf8"), parse_float=Decimal)


def number(value, *, positive=False, rate=False, integer=False):
    if isinstance(value, bool) or not isinstance(value, (int, float, Decimal)):
        raise ValueError("Expected a number")
    x = Decimal(str(value))
    if not x.is_finite() or x < 0 or (positive and not x) or (rate and x > 1):
        raise ValueError(f"Value outside allowed range: {value}")
    if integer and x != int(x):
        raise ValueError("Expected a whole number")
    return x


def dimensions(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Expected three dimensions in inches")
    return tuple(number(v, positive=True) for v in values)


def ad_cost(price, ads):
    if set(ads) == {"tacos"}:
        return price * number(ads["tacos"], rate=True)
    if set(ads) == {"cpc", "cvr", "paid_share"}:
        return (number(ads["cpc"]) * number(ads["paid_share"], rate=True)
                / number(ads["cvr"], positive=True, rate=True))
    raise ValueError("Choose tacos or cpc + cvr + paid_share")


def benchmark(factory, tacos):
    """Flat percentage reference only. Never added to the physical model."""
    # Other logistics, fulfillment, referral, ocean, customs/pack, reserve.
    return Decimal("0.45") - number(factory, rate=True) - number(tacos, rate=True)


def capacity(box, item, payload, weight):
    """Best uniform orthogonal orientation, subject to net payload."""
    count = max(prod(int(a // b) for a, b in zip(box, orientation))
                for orientation in permutations(item))
    return min(count, int(payload // weight))


def compare(config):
    c = config
    price = number(c["price"], positive=True)
    n = int(number(c["monthly_orders"], integer=True, positive=True))
    fixed = number(c["fixed_monthly"])
    common = {
        "factory": number(c["factory_per_unit"]),
        "ads": ad_cost(price, c["ads"]),
        "referral": price * number(c["referral_rate"], rate=True),
        "reserve": price * number(c["reserve_rate"], rate=True),
        "customs": number(c["customs_per_unit"]),
        "other_logistics": number(c["other_logistics_per_unit"]),
    }
    target = number(c["target_margin"], rate=True)
    box = dimensions(c["outer_carton_inner_in"])
    payload = number(c["max_payload_lb"], positive=True)
    sea = number(c["sea_per_carton"])
    peak = c.get("fee_card") == "us_peak_2026"
    if "fee_card" in c and not peak:
        raise ValueError("Unsupported fee card")
    divisor = Decimal(139) if peak else number(c["dim_divisor"], positive=True)
    carry = number(c["average_stock_days"]) * number(c["storage_per_cuft_month"]) / 30
    bands = [(number(limit, positive=True), number(fee))
             for limit, fee in c.get("demo_fee_bands", [])]
    if (not peak and not bands) or any(a[0] >= b[0] for a, b in zip(bands, bands[1:])):
        raise ValueError("Weight limits must increase")
    rows, seen = [], set()
    for option in c["options"]:
        name = option["id"]
        if not isinstance(name, str) or not name.strip() or name in seen:
            raise ValueError("Each design needs a distinct ID")
        seen.add(name)
        size = dimensions(option["inches"])
        weight = number(option["lb"], positive=True)
        units = capacity(box, size, payload, weight)
        billed = max(weight, prod(size) / divisor)
        fee = next((cost for limit, cost in bands if billed <= limit), None)
        q = quote(price, size, weight) if peak else None
        if peak:
            fee = q["fee"] if q else None
            if q:
                billed = q["billable_lb"]
        reason = None
        if option["qa_passed"] is not True:
            reason = "QA_NOT_PASSED"
        elif not units:
            reason = "CARTON_INFEASIBLE"
        elif fee is None:
            reason = "NO_FEE_BAND"
        if reason:
            rows.append(dict(id=name, status=reason))
            continue

        cartons = (n + units - 1) // units
        storage = carry
        if peak and q["tier"].endswith("bulky"):
            storage = number(c["average_stock_days"]) * number(c["bulky_storage"]) / 30
        costs = dict(common, pack=number(option["pack"]), fulfillment=fee,
                     storage=prod(size) / 1728 * storage, ocean=sea * cartons / n)
        # Charge full cartons once, including the last partially filled carton.
        before_ocean = price - sum(v for k, v in costs.items() if k != "ocean")
        contribution = before_ocean * n - sea * cartons
        margin = contribution / (price * n)
        profit = contribution - fixed
        # Each carton block peaks at its last unit. Find the first block
        # covering fixed costs, then the first non-loss unit in that block.
        full = before_ocean * units - sea
        break_even = None
        if full > 0 or (full == 0 and not fixed):
            blocks = max(1, int((fixed / full).to_integral_value(rounding=ROUND_CEILING))) if fixed else 1
            required = fixed + blocks * sea
            break_even = (max(1, int((required / before_ocean).to_integral_value(
                rounding=ROUND_CEILING))) if before_ocean else 1)
        status = ("BELOW_TARGET" if margin < target else
                  "FIXED_COST_GAP" if profit <= 0 else "ELIGIBLE")
        rows.append(dict(id=name, status=status, units_per_carton=units, cartons=cartons,
                         fulfillment_quote=q, billable_lb=billed, costs_per_unit=costs, margin=margin,
                         operating_profit=profit, contribution=contribution,
                         first_break_even_units=break_even,
                         max_tacos_for_target=margin + costs["ads"] / price - target))
    if not rows:
        raise ValueError("Supply at least one design")
    best = max((r for r in rows if r["status"] == "ELIGIBLE"),
               key=lambda r: r["operating_profit"], default=None)
    return {"sku": c["sku"], "review_candidate": best["id"] if best else None,
            "monthly_revenue": price * n, "designs": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=DEMO)
    parser.add_argument("--sweep", action="store_true",
                        help="Compare three synthetic factory and advertising budgets")
    args = parser.parse_args()
    try:
        config = load(args.path)
        result = compare(config)
        if args.sweep:
            result = []
            for factory, tacos in [(16, 15), (18, 17.5), (20, 20)]:
                f, t = number(factory) / 100, number(tacos) / 100
                scenario = compare(dict(config, factory_per_unit=number(config["price"]) * f,
                                        ads={"tacos": t}))
                result.append(dict(factory_rate=f, tacos=t, flat_margin=benchmark(f, t),
                                   candidate=scenario["review_candidate"],
                                   profits={r["id"]: r.get("operating_profit")
                                            for r in scenario["designs"]}))

    except (KeyError, TypeError, ValueError, OSError, ArithmeticError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2, default=lambda x: format(x.normalize(), "f")))


if __name__ == "__main__":
    main()
