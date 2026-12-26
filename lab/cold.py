"""Link archived marginal forecasts to the existing rush-order loss model."""

from pathlib import Path
import csv, sqlite3
import numpy as np
from scipy.special import ndtr
from .bridge import Case, evaluate
from .ppc import sample

ROOT = Path(__file__).parent


def sql(name):
    return (ROOT / "sql" / f"{name}.sql").read_text()


def evidence():
    db = sqlite3.connect(":memory:")
    db.execute(
        "CREATE TABLE history(sku TEXT, day INT, sales INT, ending INT, censored INT, PRIMARY KEY(sku,day))"
    )
    with (ROOT.parent / "forecasting/history.csv").open() as f:
        db.executemany("INSERT INTO history VALUES(?,?,?,?,?)", list(csv.reader(f))[1:])
    history = db.execute(sql("availability")).fetchall()
    db.execute(
        "CREATE TABLE clusters(pair_id INT, arm TEXT, units INT, margin REAL, spend REAL, PRIMARY KEY(pair_id,arm))"
    )
    for arm, rows in zip(("control", "test"), sample()):
        db.executemany(
            "INSERT INTO clusters VALUES(?,?,?,?,?)",
            [(i, arm, int(u), m, s) for i, (u, m, s) in enumerate(rows, 1)],
        )
    pairs = db.execute(sql("holdout")).fetchall()
    db.close()
    if len(pairs) != 36 or any(row[-1] is None for row in pairs):
        raise ValueError("Incomplete matched pairs")
    return history, pairs


def simulate(q, rho=0.25, n=10000, seed=42):
    c = Case()
    q = np.asarray(q, float)
    if (
        q.shape != (30, 5)
        or not np.isfinite(q).all()
        or (np.diff(q) < 0).any()
        or q.min() < 0
        or not 0 <= rho <= 1
    ):
        raise ValueError(
            "Expected 30 ordered daily quantile vectors and valid correlation"
        )
    rng = np.random.default_rng(seed)
    u = ndtr(
        np.sqrt(rho) * rng.normal(size=(n, 1))
        + np.sqrt(1 - rho) * rng.normal(size=(n, 30))
    )
    days = []
    for j, (a, b, m, d, e) in enumerate(q):
        values = [max(0, a - (b - a) * 2 / 3), a, b, m, d, e, e + (e - d) * 2 / 3]
        days.append(
            np.rint(np.interp(u[:, j], [0, 0.1, 0.25, 0.5, 0.75, 0.9, 1], values))
        )
    before = np.sum(days[: c.rush], axis=0)
    after = np.sum(days[c.rush :], axis=0)
    rows = []
    for lot in range(0, int(c.cash / (c.landed + c.premium)) + 1, c.carton):
        net, lost = evaluate(c, lot, before, after)
        rows.append([lot, round(float(net.mean()), 5), float(lost.mean())])
    return dict(
        rows=rows, totals=np.percentile(before + after, [10, 50, 90]).round(1).tolist()
    )


def build():
    history, pairs = evidence()
    with (ROOT.parent / "forecasting/daily.csv").open() as f:
        forecasts = list(csv.DictReader(f))
    output = {}
    for sku in sorted({r[0] for r in history}):
        subset = [r for r in forecasts if r["sku"] == sku and int(r["day"]) <= 30]
        if [int(r["day"]) for r in subset] != list(range(1, 31)):
            raise ValueError("Missing forecast date")
        q = [[float(r[k]) for k in ("p10", "p25", "p50", "p75", "p90")] for r in subset]
        h = [r for r in history if r[0] == sku]
        output[sku] = dict(history=[r[5] for r in h], daily=q, **simulate(q))
    return output
