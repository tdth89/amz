import numpy as np
import pytest
from lab.cold import simulate, evidence, build
from lab.ppc import analyze, sample


def test_pairs():
    h, p = evidence()
    assert len(p) == 36
    assert np.mean([r[-1] for r in p]) == pytest.approx(analyze(*sample())["mean"])
    assert len(h) == 420 and all((row[5] is None) == bool(row[4]) for row in h)


def test_constant_paths():
    a = simulate(np.full((30, 5), 3))
    assert a["totals"] == [90] * 3
    assert a["rows"][4] == [40, 200, 0]


def test_early_loss():
    assert all(row[2] == 1 for row in simulate(np.full((30, 5), 11))["rows"])


def test_invalid():
    with pytest.raises(ValueError):
        simulate(np.ones((29, 5)))


def test_all_skus():
    data = build()
    assert len(data) == 24
    for r in data.values():
        assert 14 <= len(r["history"]) <= 21 and None in r["history"]
        assert np.all(np.diff(np.array(r["rows"])[:, 2]) <= 0)
        assert len(r["rows"]) == 16
