# Checks on the things that looked odd in my own numbers.
# 1) 45X: the credit is in the 2026 cost base the model is calibrated on, so it's in the valuation for 2027-2029
#    and taken out from 2030. What's it worth, and how much of the late-2025 re-rating could it explain? It became
#    law in July 2025, so I rerun the implied price for the quarter-ends before that without it.
# 2) The late-2025 re-rating: did Warrior move alone or with the group?
# 3) Mine 7's grade: its technical report says volatiles could rise as the North reserves are mined and placement
#    is expected to move to high-volatile. The base (rating_anchor.py) puts half its weight on a slide to the
#    second-tier low-vol relativity (86%) between 2030 and 2033. Here each case on its own, plus a slide to today's
#    High Vol A relativity (69%).
# 4) Consensus: what 2027 price or relativity does $7.76 of EPS need on my model?
import json
import os
import scenario_tree as ST
import mine_by_mine as MB
import rating_anchor as RA
import implied_history as IH
from common import rows, save, RESULTS

base = RA.ev(ST.CAPM)
ST.NO_45X = True
no45 = RA.ev(ST.CAPM)
ST.NO_45X = False
print(f"45X: value ${base:.2f} with the credit through 2029, ${no45:.2f} without it; worth ${base-no45:.2f} a share")

# implied price before enactment, without 45X
pre = [r for r in rows("implied_history_inputs.csv") if r["date"] <= "2025-06-30"]
res45 = {}
for r in pre[-2:]:
    ev = float(r["price"]) * float(r["shares_m"]) - (float(r["cash_musd"]) - float(r["debt_musd"]))
    need = ev + (IH.TOTAL_BC - float(r["blue_creek_spent_musd"])) + MB.ARO
    rate = float(r["ust10y_pct"]) / 100 + IH.PREMIUM
    out = []
    for flag in (False, True):
        ST.NO_45X = flag
        lo, hi = 50.0, 600.0
        for _ in range(60):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if IH.pv_mines(mid, rate) < need else (lo, mid)
        out.append((lo + hi) / 2)
    ST.NO_45X = False
    res45[r["date"]] = out
    print(f"  {r['date']}: implied ${out[0]:.0f} with 45X, ${out[1]:.0f} without (law passed July 2025)")

px = {"HCC": (45.83, 88.17), "AMR": (112.48, 199.88), "CNR": (69.74, 88.51), "BTU": (13.42, 29.70)}
moves = {k: 100 * (b / a - 1) for k, (a, b) in px.items()}
print("30 Jun 2025 to 31 Dec 2025 share price moves: " + ", ".join(f"{k} {v:+.0f}%" for k, v in moves.items()))

nodrift = RA.ev(ST.CAPM, grade=RA.NO_DRIFT)
grade = {"86% second-tier low-vol by 2033": RA.ev(ST.CAPM, grade={"x": (1.0, RA.slide(0.86))}),
         "69% High Vol A by 2033": RA.ev(ST.CAPM, grade={"x": (1.0, RA.slide(0.69))})}
for name, v in grade.items():
    print(f"Mine 7 grade drift, {name}: value ${v:.2f} (no drift ${nodrift:.2f}, {v-nodrift:+.2f})")

import estimates as ES  # noqa: E402  (prints its own table)
sched = dict(MB.schedule(MB.BASE_RES))
target_eps = ES.c[2]


def eps27(plv_mt, rel):
    ST.FWD[2027], keep = plv_mt, ST.FWD[2027]
    f = ST.flow(2027, sched[2027], rel, "fwd:236")
    ST.FWD[2027] = keep
    eb = sum(v[1] for v in f.values())
    ebt = eb - ES.DA + ES.INT
    return (ebt - ES.TAX * max(ebt, 0)) / ES.SH


def solve(fn, lo, hi):
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if fn(mid) < target_eps else (lo, mid)
    return (lo + hi) / 2


plv_need = solve(lambda p: eps27(p, 0.69), 150, 400)
rel_need = solve(lambda r: eps27(ST.FWD[2027], r), 0.5, 1.2)
print(f"Consensus 2027 EPS ${target_eps:.2f} needs a 2027 premium low-vol average of ${plv_need:.0f}/mt at 69%,"
      f" or High Vol A at {rel_need:.0%} with the futures' ${ST.FWD[2027]:.0f}")
json.dump({"nodrift": nodrift, "base": base, "no45": no45, "pre45": res45, "moves": moves, "grade": grade, "plv_need": plv_need, "rel_need": rel_need},
          open(os.path.join(RESULTS, "cross_checks.json"), "w"), indent=1)

# 5) Demand. China's steel output (NBS) and the world's (worldsteel) from data/steel_demand.csv, and India's
# coking coal imports from its three main suppliers (TradeStat, data/india_coking_coal_imports.csv), Jan-Sep.
from collections import defaultdict  # noqa: E402
for r in rows("steel_demand.csv"):
    print(f"  {r['item']}: {r['value']} {r['unit']}")
ind = defaultdict(float)
for r in rows("india_coking_coal_imports.csv"):
    if int(r["month"]) <= 9:
        ind[(r["year"], r["origin"])] += float(r["quantity_kg"]) / 1e9
for o in ("AU", "US", "RU"):
    print(f"India coking coal imports Jan-Sep from {o}: {ind[('2025', o)]:.2f} Mt in 2025, {ind[('2026', o)]:.2f} Mt in 2026")
t25, t26 = (sum(v for (y, _), v in ind.items() if y == yr) for yr in ("2025", "2026"))
print(f"  all three: {t25:.2f} -> {t26:.2f} Mt ({100*(t26/t25-1):+.0f}%)")
d = json.load(open(os.path.join(RESULTS, "cross_checks.json")))
d["india"] = {"2025": t25, "2026": t26, "us": [ind[("2025", "US")], ind[("2026", "US")]], "au": [ind[("2025", "AU")], ind[("2026", "AU")]]}
json.dump(d, open(os.path.join(RESULTS, "cross_checks.json"), "w"), indent=1)
