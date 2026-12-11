# The second Blue Creek longwall as an option. Warrior hasn't published its cost or its extra tons, so I value it per
# million short tons a year of extra output and ask what long-term price it needs. Extra tons are High Vol A sold into
# the Pacific (the marginal market), at the index less the Q3 2026 Pacific gap, Blue Creek's fixed cash cost, 10%
# variable cost, sustaining capex, 14% tax and depreciation at the model's rate. Output starts in 2030 (the CFO says it
# has a lead time of a few years) and runs 20 years. Public deck to 2030, then the long-term price, real cost
# escalation 0%. The capital it can justify is the present value per annual ton; I compare it with Blue Creek's own
# first-phase cost per ton of nameplate ($1,022.9m over 6.0 Mst a year, about $170 an annual ton), which overstates a
# second longwall that reuses the shafts, plant and rail, so I also show half of it.
import json
import os
import mine_by_mine as MB
import scenario_tree as ST
from common import rows, save, RESULTS, ST_PER_MT

bc = {r["item"]: float(r["value"]) for r in rows("blue_creek_capital.csv")}
CAPEX_PER_ANNUAL_T = bc["total_spend_musd"] / 6.0


def npv_per_annual_t(L, rel, start=2030, years=20, rate=ST.CAPM):
    pv = 0.0
    for y in range(start, start + years):
        esc = (1 + ST.INFL) ** (y - 2026)
        plv = ST.deck(f"pub:{L}", y) * ST_PER_MT
        px = rel * plv - MB.PAC_GAP * esc
        e = px - MB.BC_FIXED * esc - MB.V.COST_VAR * px
        f = e - MB.CAPEX_PER_ST * esc - MB.V.TAX * max(0.0, e - MB.DA_PER_ST)
        pv += f / (1 + rate) ** (y - 2026)
    return pv  # $ per annual short ton, today's value


def solve(rel, target):
    lo, hi = 100.0, 500.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if npv_per_annual_t(m, rel) < target else (lo, m)
    return (lo + hi) / 2


out, res = [], {}
for rel in (0.69, 0.79):
    v = npv_per_annual_t(229.0 if rel == 0.69 else 208.0, rel)
    full, half = solve(rel, CAPEX_PER_ANNUAL_T), solve(rel, CAPEX_PER_ANNUAL_T / 2)
    res[str(rel)] = {"npv_at_anchor": v, "be_full_capex": full, "be_half_capex": half}
    out.append([f"{int(rel*100)}%", round(v, 1), round(full), round(half)])
    print(f"High Vol A {rel:.0%}: present value ${v:.0f} per annual ton at the central anchor; it pays back first-phase capital"
          f" (${CAPEX_PER_ANNUAL_T:.0f}/annual t) at a ${full:.0f} long-term price, half of it at ${half:.0f}")
save("blue_creek_option.csv", ["high_vol_a", "pv_per_annual_st_at_anchor", "breakeven_lt_plv_full_capex", "breakeven_lt_plv_half_capex"], out)
json.dump({"capex_per_annual_t": CAPEX_PER_ANNUAL_T, "res": res}, open(os.path.join(RESULTS, "blue_creek_option.json"), "w"), indent=1)
