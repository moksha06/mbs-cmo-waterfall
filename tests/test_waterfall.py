import numpy as np
from cmo import Pool, pool_cashflows, Tranche, run_waterfall, wal
from cmo.waterfall import window

def deal():
    return [Tranche("A", 40e6, .0675), Tranche("B", 30e6, .0675), Tranche("C", 20e6, .0675), Tranche("Z", 10e6, .0675, True)]

def test_cash_is_conserved():
    for psa in (0, 100, 300, 800):
        cf = pool_cashflows(Pool(), psa)
        r = run_waterfall(deal(), cf)
        assert abs(r["_residual"]).max() < 1e-4          # nothing created or lost

def test_all_principal_repaid():
    cf = pool_cashflows(Pool(), 150)
    r = run_waterfall(deal(), cf)
    paid = sum(r[t]["principal"].sum() for t in "ABCZ")
    accrued = r["Z"]["accrued"].sum()
    assert abs(paid - (100e6 + accrued)) < 1

def test_sequential_order():
    r = run_waterfall(deal(), pool_cashflows(Pool(), 200))
    assert window(r["A"]["principal"])[1] <= window(r["B"]["principal"])[0]
    assert window(r["B"]["principal"])[1] <= window(r["C"]["principal"])[0]

def test_faster_prepay_shortens_life():
    w = [wal(run_waterfall(deal(), pool_cashflows(Pool(), p))["C"]["principal"]) for p in (50, 150, 400)]
    assert w[0] > w[1] > w[2]

def test_zero_psa_is_plain_amortization():
    cf = pool_cashflows(Pool(), 0)
    assert np.allclose(cf["prepaid"], 0)
    assert abs(cf["principal"].sum() - 100e6) < 1
