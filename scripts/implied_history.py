# What long-term premium low-vol price the market was paying for at every quarter-end since 2021. Same mine-by-mine
# model as today (69% High Vol A, Mine 7 +20 Mt), discounted at that date's ten-year Treasury yield plus the same
# beta x equity premium as today (0.71 x 4.62%), a flat real price from 2027, and each date's enterprise value:
# price x shares less (cash - debt), plus the Blue Creek capital still to spend at the time, since the model's
# mines include a finished Blue Creek (spend interpolated between the totals Warrior disclosed). Today's mine plan
# and costs at every date, so this shows
# how the market's coal assumption moved, not what anyone modelled at the time. Leases are left out throughout.
import json
import os
import scenario_tree as ST
import mine_by_mine as MB
from common import rows, save, RESULTS

TOTAL_BC = 1022.9


PREMIUM = ST.CAPM - MB.m["ust10y_pct"] / 100     # beta x equity premium, held at today's value


def pv_mines(L, rate):
    pv, _ = ST.value(rate, MB.stays, f"flat:{L}", 20.0, by_mine=True)
    return sum(pv.values())


out = []
for r in rows("implied_history_inputs.csv"):
    ev = float(r["price"]) * float(r["shares_m"]) - (float(r["cash_musd"]) - float(r["debt_musd"]))
    need = ev + (TOTAL_BC - float(r["blue_creek_spent_musd"])) + MB.ARO
    rate = float(r["ust10y_pct"]) / 100 + PREMIUM
    lo, hi = 50.0, 600.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv_mines(mid, rate) < need else (lo, mid)
    L = (lo + hi) / 2
    lo, hi = 50.0, 600.0
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if pv_mines(mid, ST.CAPM) < need else (lo, mid)
    L_flat = (lo + hi) / 2
    out.append([r["date"], float(r["price"]), round(ev), float(r["ust10y_pct"]), round(100 * rate, 2), round(L, 1), round(L_flat, 1), L, L_flat])
    print(f"{r['date']}: price ${float(r['price']):.2f}, EV ${ev:,.0f}m, 10y {float(r['ust10y_pct']):.2f}% -> rate {100*rate:.2f}%;"
          f" implied long-term PLV ${L:.0f}/mt (at today's 8.30%: ${L_flat:.0f})")
vals = [o[7] for o in out]
print(f"Range {min(vals):.0f}-{max(vals):.0f}; 2021-2024 quarter-ends {min(vals[:16]):.0f}-{max(vals[:16]):.0f}; since 2025 {min(vals[16:]):.0f}-{max(vals[16:]):.0f}")
save("implied_history.csv", ["date", "price", "ev_musd", "ust10y_pct", "rate_pct", "implied_lt_plv", "implied_at_830"], [o[:7] for o in out])
json.dump({"dated": {o[0]: o[7] for o in out}, "at830": {o[0]: o[8] for o in out}}, open(os.path.join(RESULTS, "implied_history.json"), "w"), indent=1)
