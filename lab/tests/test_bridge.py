from lab.bridge import Case, solve, evaluate, constrained, replace
import numpy as np
import pytest


def test_lost_sales_before_arrival():
    net, lost = evaluate(Case(), 10, np.array([60]), np.array([3]))
    assert net[0] == -2.5 and lost[0]


def test_baseline():
    assert solve()[0][0][1] == 0


def test_no_cash():
    assert constrained(solve(Case(cash=0))[0]) is None


def test_no_upside():
    assert solve(Case(margin=2))[1][0] == 0


def test_service():
    rows, best = solve()
    assert best[0] == 110 and constrained(rows)[0] == 120
    assert all(r[0] * 7 <= 1050 for r in rows)


def test_late():
    assert constrained(solve(Case(rush=15))[0]) is None


def test_timing():
    with pytest.raises(ValueError):
        solve(Case(rush=31))
