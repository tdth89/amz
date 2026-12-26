from dataclasses import replace
import numpy as np
import pytest
from src.forecasting.chronos_engine import (
    Policy,
    mask_stockouts,
    order,
    decide,
    loss,
    explain,
)
from forecasting.backtest import generate

P = Policy()


def test_fractile():
    assert P.fractile == 0.8 and P.horizon == 42
    assert replace(P, shortage=2).fractile == 0.5
    assert replace(P, shortage=1).fractile == 1 / 3


@pytest.mark.parametrize("pos", [100, 101, 500])
def test_covered(pos):
    assert decide([100] * 10, pos, P)["units"] == 0


def test_constraints():
    assert order(980, 800, P) == 180
    assert order(980, 0, replace(P, cash=59.99)) == 0
    assert decide([980], 0, P)["budget_binding"]
    assert decide([980], 0, P)["units"] == 240


def test_carton_tradeoff():
    r = decide([13], 0, P)
    assert r["rounded_units"] == 24 and r["units"] == 12
    assert "Cancel if position reaches 13" in explain(r)


def test_matches_enumeration():
    rng = np.random.default_rng(800)
    for _ in range(50):
        d = rng.integers(0, 500, 240)
        pos = int(rng.integers(-20, 200))
        q = decide(d, pos, P)["units"]
        assert loss(pos + q - d, P).mean() == min(
            loss(pos + x - d, P).mean() for x in range(0, 241, 12)
        )


def test_mask():
    s = [0] * 7 + [2]
    e = [1] * 7 + [0]
    assert np.isnan(mask_stockouts(s, e)[-1])
    assert mask_stockouts(s, e, [False] * 8)[-1] == 2
    assert mask_stockouts(s, e)[0] == 0
    with pytest.raises(ValueError):
        mask_stockouts(s, [0] * 8)


@pytest.mark.parametrize(
    "kw",
    [
        dict(pack=0),
        dict(lead=-1),
        dict(cash=-1),
        dict(surplus=0),
        dict(shortage=float("nan")),
    ],
)
def test_invalid(kw):
    with pytest.raises(ValueError):
        Policy(**kw)


def test_horizon_distribution():
    paths = np.array([[0, 10], [10, 0]])
    assert decide(paths.sum(axis=1), 0, P)["target"] == 10
    assert np.quantile(paths, 0.8, axis=0).sum() != 10


def test_seeded():
    a = list(generate(811, 24, P))
    assert set(len(x[0]) for x in a) == set(range(14, 22))
    np.testing.assert_equal(a[0][0], next(generate(811, 1, P))[0])


def test_read_only():
    from src.forecasting.chronos_engine import copilot_payload

    payload = copilot_payload(decide([980], 800, P))
    assert payload["approval_required"] and not payload["allowed_tools"]
    assert "15 cartons (180 units)" in payload["approved_summary"]


def test_snapshot_accounting():
    import csv
    from pathlib import Path

    with (Path(__file__).parents[1] / "results.csv").open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 72
    for r in rows:
        q = int(r["units"])
        assert q % 12 == 0 and q * 5 <= 1200
        assert float(r["cost"]) == loss(int(r["position"]) + q - int(r["actual"]), P)
