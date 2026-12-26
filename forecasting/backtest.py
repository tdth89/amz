"""Seeded 24-SKU synthetic holdout. Run from the repository root."""

import os, csv
from pathlib import Path
import numpy as np
from src.forecasting.chronos_engine import (
    Policy,
    mask_stockouts,
    forecast,
    decide,
    order,
    explain,
)


def generate(seed, count, p):
    rng = np.random.default_rng(seed)
    for i in range(count):
        n = 14 + i % 8
        rate = rng.uniform(2, 10)
        phase = rng.integers(0, 7)
        time = np.arange(n + p.horizon)
        trend = rng.uniform(-0.006, 0.009)
        demand = rng.poisson(
            rate
            * (1 + trend * time)
            * (1 + 0.25 * np.cos(2 * np.pi * (time + phase) / 7))
        )
        capacity = rng.integers(15, 25, n)
        capacity[rng.choice(n, 2, replace=False)] = 0
        sold = np.minimum(demand[:n], capacity)
        end = capacity - sold
        history = mask_stockouts(sold, end)
        yield history, int(demand[n:].sum()), int(rate * rng.uniform(24, 42)), sold, end


def write(path, rows):
    with path.open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def run():
    p = Policy()
    root = Path(__file__).parent
    cal = list(generate(810, 240, p))
    hold = [row for seed in range(811, 831) for row in generate(seed, 24, p)]
    histories = [x[0] for x in cal + hold]
    actual = np.array([x[1] for x in cal])
    ma = np.array([np.nanmean(x) * p.horizon for x in histories])
    daily = forecast(histories, p.horizon, os.getenv("BOLT_PATH"))
    anchor = daily[:, :, 2].astype(float).sum(axis=1)
    rows = []
    daily_rows = []
    for label, base in [("MA_fixed", ma), ("MA_policy", ma), ("Bolt_policy", anchor)]:
        errors = (actual - base[: len(cal)]) / np.maximum(base[: len(cal)], 1)
        for j, (history, truth, pos, sold, end) in enumerate(hold):
            idx = len(cal) + j
            sku = f"SYN-{j+1:02}"
            center = base[idx]
            scenarios = np.maximum(0, center + max(center, 1) * errors)
            if label == "MA_fixed":
                target = center + 12
                qty = order(target, pos, p)
                result = dict(
                    target=target,
                    position=pos,
                    units=qty,
                    cartons=qty // p.pack,
                    cash_used=qty * p.unit_cost,
                )
            else:
                result = decide(scenarios, pos, p)
                qty = result["units"]
            if label == "Bolt_policy" and j < 24:
                for k, values in enumerate(daily[idx]):
                    daily_rows.append(
                        dict(
                            sku=sku,
                            day=k + 1,
                            **{
                                name: round(float(value), 4)
                                for name, value in zip(
                                    ("p10", "p25", "p50", "p75", "p90"), values
                                )
                            },
                        )
                    )
                if j == 0:
                    print(sku, explain(result))
            shortage = max(0, truth - pos - qty) * p.shortage
            surplus = max(0, pos + qty - truth) * p.surplus
            rows.append(
                dict(
                    method=label,
                    seed=811 + j // 24,
                    sku=sku,
                    days=len(history),
                    masked=int(np.isnan(history).sum()),
                    actual=truth,
                    shortage=shortage,
                    surplus=surplus,
                    cost=shortage + surplus,
                    **{
                        k: round(v, 4) if isinstance(v, float) else v
                        for k, v in result.items()
                    },
                )
            )
    write(
        root / "results.csv",
        sorted(
            [r for r in rows if r["seed"] == 811], key=lambda r: len(r), reverse=True
        ),
    )
    write(root / "daily.csv", daily_rows)
    write(
        root / "history.csv",
        [
            dict(
                sku=f"SYN-{j+1:02}",
                day=k + 1,
                sales=s,
                ending=e,
                censored=int(np.isnan(x)),
            )
            for j, (h, _, _, sales, ends) in enumerate(hold[:24])
            for k, (x, s, e) in enumerate(zip(h, sales, ends))
        ],
    )
    sensitivity = []
    for seed in range(811, 831):
        record = dict(seed=seed)
        for method in ("MA_fixed", "MA_policy", "Bolt_policy"):
            cohort = [r for r in rows if r["seed"] == seed and r["method"] == method]
            for key in ("shortage", "surplus", "cost"):
                record[method + "_" + key] = sum(r[key] for r in cohort)
        sensitivity.append(record)
    write(root / "sensitivity.csv", sensitivity)
    for method in dict.fromkeys(r["method"] for r in rows):
        subset = [r for r in rows if r["method"] == method and r["seed"] == 811]
        total = sum(r["cost"] for r in subset)
        if method == "MA_fixed":
            baseline = total
        print(
            method,
            *(sum(r[key] for r in subset) for key in ("shortage", "surplus", "cost")),
            f"{1-total/baseline:.2%} savings",
            sum(r["actual"] <= r["target"] for r in subset),
            "at or below target",
        )


if __name__ == "__main__":
    run()
