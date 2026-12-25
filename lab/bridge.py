"""Synthetic expedited supply scenario for AMZ Command. All amounts in USD."""

from dataclasses import dataclass, replace
import numpy as np


@dataclass(frozen=True)
class Case:
    stock: int = 50
    daily: float = 5
    rush: int = 5
    regular: int = 30
    margin: float = 20 - 5 - 3 - 4 - 1
    premium: float = 2
    carry: float = 0.5
    landed: float = 5
    cash: float = 1050
    carton: int = 10


def evaluate(c, q, before, after):
    remaining = np.maximum(c.stock - before, 0)
    need = np.maximum(after - remaining, 0)
    saved = np.minimum(q, need)
    net = c.margin * saved - c.premium * q - c.carry * (q - saved)
    return net, (before > c.stock) | (need > q)


def solve(c=Case(), seed=42, n=10000):
    if not all(np.isfinite(v) and v >= 0 for v in vars(c).values()) or not (
        0 <= c.rush < c.regular and c.carton > 0 and c.landed + c.premium > 0 and n > 0
    ):
        raise ValueError("Invalid planning inputs")
    rng = np.random.default_rng(seed)
    before = rng.poisson(c.daily * c.rush, n)
    after = rng.poisson(c.daily * (c.regular - c.rush), n)
    rows = []
    for q in range(0, int(c.cash / (c.landed + c.premium)) + 1, c.carton):
        net, loss = evaluate(c, q, before, after)
        rows.append(
            (
                q,
                float(net.mean()),
                float(loss.mean()),
                *map(float, np.percentile(net, [5, 95])),
            )
        )
    return rows, max(rows, key=lambda r: r[1])


if __name__ == "__main__":
    for case in [
        Case(),
        replace(Case(), daily=4),
        replace(Case(), rush=15),
        replace(Case(), margin=2),
    ]:
        rows, best = solve(case)
        print(case, "best", best)
        if case == Case():
            print("units,mean_net,prob_any_unmet,p05,p95")
            for row in rows:
                print(*row, sep=",")


def constrained(rows, limit=0.10):
    """Return None if no affordable lot meets the service requirement."""
    if not 0 <= limit <= 1:
        raise ValueError("Invalid risk limit")
    return max(
        (r for r in rows if r[2] <= limit and r[1] > 0),
        key=lambda r: r[1],
        default=None,
    )


if __name__ == "__main__":
    print("Base case under 10% risk cap:", constrained(solve()[0]))
