# Waterfall 🌊

**A sequential-pay CMO built from scratch in Python.** It turns a $100M pool of 30-year mortgages into four bonds (A, B, C and an accrual Z tranche) and shows where every dollar goes, month by month, at any prepayment speed.

![Waterfall](output/waterfall_preview.png)

> **Why I built this.** I'd read about CMOs and tranches, but I wanted to learn it properly myself. The best way I know is to build the waterfall, follow every dollar, and break it with different prepayment speeds.

## What it shows

Average life in years, with the pool priced off this week's Freddie Mac 30-year rate (7.21%, so WAC is 7.25% and the bond coupon is 6.75%):

| Prepayment speed | A ($40M) | B ($30M) | C ($20M) | Z ($10M) |
|---|---|---|---|---|
| 50 PSA (rates rise) | 5.0 | 12.4 | 17.2 | 24.6 |
| 150 PSA (rates flat) | 3.0 | 7.4 | 11.6 | 19.5 |
| 500 PSA (refi wave) | 1.6 | 3.4 | 5.2 | 9.0 |

**What I took away:**
- **A barely moves.** Its life swings 3.4 years from slow to fast. Z swings 15.6 years. Same mortgages, very different bonds. That's the point of tranching: it hands the prepayment risk to whoever is paid to take it.
- **The Z tranche speeds up everyone else.** For years, Z's interest isn't paid out in cash. It's added to Z's balance and used to pay down A, B and C faster.
- **Contraction and extension risk are real.** Fast prepayments send cash back early, when rates are low. Slow ones lock it up at an old rate.

## How it works

```
cmo/pool.py       pool cash flows: level-pay amortization + PSA prepayments
cmo/waterfall.py  sequential waterfall with Z accrual; WAL and payment windows
tests/            cash is conserved, all principal is repaid, order holds, faster = shorter
scripts/build.py  pulls the mortgage rate from FRED, runs 0-800 PSA, builds the page
```

Each month: every tranche earns interest at the coupon. A, B and C get theirs in cash. While any of them is outstanding, Z's interest is added to its balance instead, and the same amount of cash joins the principal. Principal then pays A in full, then B, then C, then Z.

The page runs the same engine in the browser so you can drag any speed. A self-test checks that it matches the Python engine to the cent.

## Run it

```bash
python3 -m pytest -q tests     # 5 checks
python3 scripts/build.py       # -> output/waterfall.html
```

## Next

- PAC and support tranches: protect one bond's schedule by pushing the risk onto another
- Prepayment speeds driven by rates (a simple refinance-incentive curve) in place of fixed PSA
- Price each tranche off the Treasury curve and show its option-adjusted spread

Learning project, not investment advice.
