# Quarterly tracker: the long-term premium low-vol price (real 2026 $/mt) the market implies for Warrior and
# Alpha, at each quarter-end. Warrior's main line comes from the mine-by-mine model (implied_history.py). For a
# like-for-like comparison, both Warrior and Alpha also go through the simpler one-company method from
# peer_surface.py (Warrior's enterprise value plus Blue Creek capital still to spend, as in implied_history.py), on a flat real long-term price from 2027, no fixed-price
# book, and the dated rate (10y on the day plus the same 3.29-point premium as Warrior), so the two lines are
# comparable with each other and not with any broker's number.
# Big caveat: both use today's operating base (2026 costs, current reserves topped up by the tons mined since
# that date). Alpha in 2021-22 still had thermal coal and a different cost base, so its early points are rough.
# Quarters where Alpha's XBRL has no LongTermDebt tag are skipped, not filled in.
# To refresh each quarter: add a row to data/implied_history_inputs.csv and data/amr_quarterly.csv, rerun.
import os
import json
import peer_surface as PS
import implied_history as IH
from common import rows, save, RESULTS

hcc, hev = {}, {}
for r in rows("implied_history_inputs.csv"):
    hcc[r["date"]] = float(r["ust10y_pct"])
    hev[r["date"]] = (float(r["price"]) * float(r["shares_m"]) - float(r["cash_musd"]) + float(r["debt_musd"])
                      + IH.TOTAL_BC - float(r["blue_creek_spent_musd"]))
res_h = json.load(open(os.path.join(RESULTS, "implied_history.json")))["dated"]

c = PS.P["AMR"]
base_life, keep_fixed = c["life_tons"], c["fixed_2027_tons"]
c["fixed_2027_tons"] = 0.0
w = PS.P["HCC"]
w_life = w["life_tons"]


def solve(t, ev, rate):
    lo, hi = 0.0, 1500.0
    for _ in range(70):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if PS.nav(t, m, 0.69, "flat", rate) < ev else (lo, m)
    return (lo + hi) / 2


out = []
for r in rows("amr_quarterly.csv"):
    d = r["date"]
    y10 = hcc.get(d)
    h = res_h.get(d)
    a = hs = None
    yrs_back = 2026.94 - (int(d[:4]) + (int(d[5:7]) - 0.5) / 12)
    rate = y10 / 100 + IH.PREMIUM
    w["life_tons"] = w_life + w["tons"] * max(0.0, yrs_back)
    hs = solve("HCC", hev[d], rate)
    if r["debt_musd"]:
        c["life_tons"] = base_life + c["tons"] * max(0.0, yrs_back)
        ev = float(r["price"]) * float(r["shares_m"]) - float(r["cash_musd"]) + float(r["debt_musd"])
        a = solve("AMR", ev, rate)
    out.append([d, round(h), round(hs), round(a) if a else ""])
    print(f"{d}: Warrior ${h:.0f} (simple method ${hs:.0f})" + (f", Alpha ${a:.0f}, gap ${a-hs:.0f}" if a else ", Alpha skipped (no debt tag)"))
c["life_tons"], c["fixed_2027_tons"], w["life_tons"] = base_life, keep_fixed, w_life
save("implied_tracker.csv", ["date", "hcc_implied_plv", "hcc_simple_plv", "amr_simple_plv"], out)
