"""Independent synthetic matched pairs. Values are USD per cluster per 28 days."""

import numpy as np
from scipy.stats import t, nct


def analyze(control, treatment):
    """Rows contain total units, pre-ad contribution per unit and spend."""
    a, b = [np.asarray(x, dtype=float) for x in (control, treatment)]
    if a.shape != b.shape or a.ndim != 2 or a.shape[1] != 3 or len(a) < 2:
        raise ValueError("Supply at least two complete pairs")
    for x in (a, b):
        if not np.isfinite(x).all() or (x[:, [0, 2]] < 0).any() or (x[:, 0] % 1).any():
            raise ValueError("Invalid units, margin or spend")

    def contribution(x):
        return x[:, 0] * x[:, 1] - x[:, 2]

    delta = contribution(b) - contribution(a)
    n = len(delta)
    se = delta.std(ddof=1) / np.sqrt(n)
    if se == 0:
        raise ValueError("No pair variation for inference")
    half = t.ppf(0.975, n - 1) * se
    return dict(
        pairs=n,
        mean=delta.mean(),
        low=delta.mean() - half,
        high=delta.mean() + half,
        spend=(b[:, 2] - a[:, 2]).mean(),
    )


def required_pairs(mde=20, sd=40):
    """Two-sided paired t-test, 5% size, 80% target power."""
    if not all(np.isfinite(x) and x > 0 for x in (mde, sd)):
        raise ValueError("Expected positive inputs")
    for n in range(2, 10001):
        cut = t.ppf(0.975, n - 1)
        shift = mde * np.sqrt(n) / sd
        if nct.sf(cut, n - 1, shift) + nct.cdf(-cut, n - 1, shift) >= 0.8:
            return n
    raise ValueError("More than 10000 pairs required")


def sample():
    # Two cluster outcomes per pair with shared baseline volume. Randomly assign one to treatment.
    rng = np.random.default_rng(2027)
    base = rng.integers(80, 151, (36, 1))
    units = base + rng.integers(-8, 9, (36, 2))
    arm = rng.integers(0, 2, 36)
    rows = np.arange(36)
    control = [(u, 7, 200) for u in units[rows, 1 - arm]]
    treatment = [(u + 7, 7, 240) for u in units[rows, arm]]
    return control, treatment


if __name__ == "__main__":
    print(required_pairs(), analyze(*sample()))
