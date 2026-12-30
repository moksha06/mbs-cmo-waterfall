"""Mortgage pool cash flows under the PSA prepayment convention."""
from dataclasses import dataclass
import numpy as np


@dataclass
class Pool:
    balance: float = 100_000_000   # original face
    wac: float = 0.0725            # what borrowers pay
    coupon: float = 0.0675         # what investors get (WAC minus servicing and guarantee fee)
    term: int = 360                # months
    age: int = 0                   # months already seasoned


def psa_smm(month_age: int, psa: float) -> float:
    """PSA 100 = CPR ramps 0.2%/month to 6% at month 30, then stays flat.
    SMM is the monthly share of the remaining balance that prepays."""
    cpr = 0.06 * min(month_age, 30) / 30 * psa / 100
    cpr = min(cpr, 0.999)
    return 1 - (1 - cpr) ** (1 / 12)


def pool_cashflows(pool: Pool, psa: float) -> dict:
    n = pool.term - pool.age
    bal = pool.balance
    r = pool.wac / 12
    out = {k: np.zeros(n) for k in ("balance", "interest", "scheduled", "prepaid", "principal")}
    for t in range(n):
        if bal <= 1e-6:
            break
        remaining = n - t
        payment = bal * r / (1 - (1 + r) ** -remaining)
        sched = payment - bal * r
        prepay = (bal - sched) * psa_smm(pool.age + t + 1, psa)
        out["balance"][t] = bal
        out["interest"][t] = bal * pool.coupon / 12   # pass-through interest to investors
        out["scheduled"][t] = sched
        out["prepaid"][t] = prepay
        out["principal"][t] = sched + prepay
        bal -= sched + prepay
    return out
