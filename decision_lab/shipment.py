"""Case 08. Enumerate synthetic US peak-season replenishment plans."""
import argparse
import csv
import sys
from decimal import Decimal
from math import ceil, floor, isfinite, prod

from .fba import quote
from .profit import DEMO, capacity, load


def freight(count, volume, kg, lcl, fcl):
    slots = min(floor(60 / volume), floor(20000 / kg))
    choices = [(lcl * max(1, count * volume, count * kg / 1000), "LCL")]
    if slots:
        full, tail = divmod(count, slots)
        choices.append((ceil(count / slots) * fcl, "FCL"))
        if full and tail:
            choices.append((full * fcl + 200 + lcl * max(1, tail * volume, tail * kg / 1000),
                            "FCL+LCL"))
    return min(choices)


def plans(monthly=10000, buffer=15, lcl=150, fcl=6000, limit=50000):
    if any(not isfinite(v) or v < 0 for v in (monthly, buffer, lcl, fcl, limit)) or not monthly:
        raise ValueError("Use positive demand and finite nonnegative inputs")
    config = load(DEMO.with_name("packaging_peak.json"))
    for opt in config["options"]:
        if not opt["qa_passed"]:
            continue
        name, dims, weight = opt["id"], opt["inches"], opt["lb"]
        fee = float(quote(40, dims, weight)["fee"])
        boxes = [(24, 16, 12)]
        if name == "B":
            boxes.append((Decimal("22.5"), 16, 12))
        if name == "C":
            boxes.append((24, 16, 8))
        for box in boxes:
            units = capacity(box, dims, 30, weight)
            volume = prod((float(v) + .5) * .0254 for v in box)
            kg = units * float(weight) * .45359237 + .6
            for days in range(1, 91):
                batch = ceil(monthly * days / 30)
                safety = monthly * buffer / 30
                if safety + batch > limit:
                    continue
                cartons = ceil(batch / units)
                ocean, mode = freight(cartons, volume, kg, lcl, fcl)
                delivery = (ocean + 350 + 2 * cartons) * monthly / batch
                storage = (safety + batch / 2) * float(prod(dims)) / 1728 * 2.4
                # $40 less factory, customs, other logistics, referral, ads, reserve.
                profit = monthly * (13.40 - fee - float(opt["pack"])) - delivery - storage - 2000
                yield dict(design=name, inner_inches="x".join(map(str, box)), days=days,
                           units=batch, cartons=cartons, cbm=round(volume * cartons, 3),
                           mode=mode, freight_month=round(delivery, 2), storage_month=round(storage, 2),
                           profit_month=round(profit, 2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for key, default in dict(monthly=10000, buffer=15, lcl=150, fcl=6000, limit=50000).items():
        parser.add_argument("--" + key, type=int, default=default)
    try:
        rows = sorted(plans(**vars(parser.parse_args())), key=lambda r: -r["profit_month"])
    except ValueError as exc:
        parser.error(str(exc))
    if not rows:
        parser.error("No feasible batch under this inventory limit")
    writer = csv.DictWriter(sys.stdout, fieldnames=rows[0])
    writer.writeheader()
    writer.writerows(rows)
