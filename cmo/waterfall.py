"""Sequential-pay CMO with an accrual (Z) tranche.

Each month:
1. Every tranche earns interest on its balance at its coupon.
2. A, B and C get that interest in cash. Z does not: its interest is added to
   its own balance (it "accretes"), and the cash is used to pay down principal instead.
3. Principal available = pool principal + Z's accrued interest. It goes to A until A is
   gone, then B, then C, then Z.
"""
from dataclasses import dataclass
import numpy as np


@dataclass
class Tranche:
    name: str
    balance: float
    coupon: float
    accrual: bool = False


def run_waterfall(tranches: list[Tranche], pool_cf: dict) -> dict:
    n = len(pool_cf["principal"])
    bal = {tr.name: tr.balance for tr in tranches}
    res = {tr.name: {k: np.zeros(n) for k in ("balance", "interest", "principal", "accrued")} for tr in tranches}
    residual = np.zeros(n)
    for t in range(n):
        accrued_total = 0.0
        cash_interest = 0.0
        for tr in tranches:
            res[tr.name]["balance"][t] = bal[tr.name]
            i = bal[tr.name] * tr.coupon / 12
            # Z accretes only while a senior tranche is still outstanding
            seniors_left = any(bal[o.name] > 1e-6 for o in tranches if not o.accrual)
            if tr.accrual and seniors_left:
                res[tr.name]["accrued"][t] = i
                bal[tr.name] += i
                accrued_total += i
            else:
                res[tr.name]["interest"][t] = i
                cash_interest += i
        avail = pool_cf["principal"][t] + accrued_total
        for tr in tranches:                       # strict sequence
            pay = min(avail, bal[tr.name])
            res[tr.name]["principal"][t] = pay
            bal[tr.name] -= pay
            avail -= pay
        residual[t] = pool_cf["interest"][t] + pool_cf["principal"][t] - cash_interest - sum(
            res[tr.name]["principal"][t] for tr in tranches)
    res["_residual"] = residual
    return res


def wal(principal: np.ndarray) -> float:
    """Weighted average life in years: average time until each dollar of principal comes back."""
    tot = principal.sum()
    return float((np.arange(1, len(principal) + 1) * principal).sum() / tot / 12) if tot > 0 else 0.0


def window(principal: np.ndarray) -> tuple[int, int]:
    idx = np.nonzero(principal > 1)[0]
    return (int(idx[0]) + 1, int(idx[-1]) + 1) if len(idx) else (0, 0)
