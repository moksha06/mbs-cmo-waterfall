"""Runs the deal across prepayment speeds and builds output/waterfall.html."""
import csv, io, json, sys, urllib.request
sys.path.insert(0, ".")
from cmo import Pool, pool_cashflows, Tranche, run_waterfall, wal
from cmo.waterfall import window

def mortgage_rate():
    try:
        txt = urllib.request.urlopen("https://fred.stlouisfed.org/graph/fredgraph.csv?id=MORTGAGE30US", timeout=20).read().decode()
        rows = [r for r in csv.reader(io.StringIO(txt))][1:]
        d, v = rows[-1]
        return d, float(v) / 100
    except Exception:
        return "fallback", 0.072

as_of, rate = mortgage_rate()
wac = round(rate * 400) / 400            # nearest 1/4 point, as new pools are
coupon = wac - 0.005
pool = Pool(wac=wac, coupon=coupon)
deal = [Tranche("A", 40e6, coupon), Tranche("B", 30e6, coupon), Tranche("C", 20e6, coupon), Tranche("Z", 10e6, coupon, True)]

table = []
for psa in range(0, 801, 25):
    cf = pool_cashflows(pool, psa)
    r = run_waterfall(deal, cf)
    assert abs(r["_residual"]).max() < 1e-4
    row = {"psa": psa, "pool_wal": wal(cf["principal"])}
    for tr in deal:
        s, e = window(r[tr.name]["principal"])
        row[tr.name] = {"wal": wal(r[tr.name]["principal"]), "start": s, "end": e}
    table.append(row)

check = run_waterfall(deal, pool_cashflows(pool, 165))   # for the page's self-test
data = {"as_of": as_of, "rate": rate, "wac": wac, "coupon": coupon, "face": pool.balance,
        "tranches": [{"name": t.name, "balance": t.balance, "accrual": t.accrual} for t in deal],
        "table": table,
        "check": {"psa": 165, "A_principal_m24": round(float(check["A"]["principal"][23]), 2),
                   "Z_balance_m60": round(float(check["Z"]["balance"][59]), 2),
                   "C_wal": wal(check["C"]["principal"])}}
json.dump(data, open("output/deal.json", "w"), indent=1)
html = open("web/template.html").read().replace("__DATA__", json.dumps(data))
open("output/waterfall.html", "w").write(html)
print(f"Rate {rate:.2%} ({as_of}) -> WAC {wac:.2%}, coupon {coupon:.2%}")
for p in (50, 100, 150, 300, 500):
    r = next(x for x in table if x["psa"] == p)
    print(p, " ".join(f"{t}:{r[t]['wal']:.1f}y" for t in "ABCZ"))
