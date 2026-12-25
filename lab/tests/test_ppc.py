import pytest
from lab.ppc import analyze, sample, required_pairs


def test_all_sales_and_spend():
    r = analyze([[10, 7, 20], [12, 7, 30]], [[14, 7, 40], [14, 7, 50]])
    assert r["mean"] == 1 and r["spend"] == 20


def test_symmetry():
    a, b = sample()
    assert analyze(a, b)["low"] == pytest.approx(-analyze(b, a)["high"])


def test_power():
    assert required_pairs() == 34
    assert required_pairs(30) < 34


@pytest.mark.parametrize(
    "bad",
    [[], [[1, 7, 20]], [[1, 7, -1], [1, 7, 1]], [[1, 7, float("nan")], [2, 7, 1]]],
)
def test_invalid(bad):
    with pytest.raises(ValueError):
        analyze(bad, bad)


def test_width():
    r = analyze(*sample())
    assert r["low"] < 0 < r["high"]
