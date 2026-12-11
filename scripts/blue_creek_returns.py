# What Blue Creek earns on the $1,022.9m it cost, at today's Pacific netback and at the reserve deck.
#
# Blue Creek's own cash cost is not disclosed. I bound it from the Q3 2026 call: Blue Creek volumes took
# about $8/st off the company's $104.98 cash cost. If Blue Creek was a share s of tons sold, the legacy
# mines ran at about $104.98 + $8 and Blue Creek at that less $8/s. s runs from 37.5% to 45%
# (the low end is Blue Creek's share of Q3 2026 production in MSHA data).
# Pacific netback is the Q3 2026 number from discount_anatomy.py. Blue Creek is "primarily sold into Asia",
# so all of its tons get the Pacific price here.
import json
import os
from common import rows, save, RESULTS, ST_PER_MT

bc = {r["item"]: float(r["value"]) for r in rows("blue_creek_capital.csv")}
res = {r["mine"]: r for r in rows("reserves_by_mine.csv")}
CAPITAL = bc["total_spend_musd"]
msha = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
TONS = msha["rates"]["Blue Creek"]["last_four_quarters"]   # MSHA, last four quarters
SGA_PER_ST = 80 / 14.5         # company SG&A spread per ton
CAPEX_PER_ST = 120 / 14.5      # sustaining capex per ton
TAX = 0.14
PAC_GAP = 46.98
COST_VAR = 0.10
life = (float(res["Blue Creek"]["reserves_mt"])) / ST_PER_MT / TONS
dep = CAPITAL / (TONS * life)

legacy = bc["q3_2026_cash_cost_per_st"] + bc["q3_2026_cost_reduction_per_st"]
q3 = {r["mine"]: float(r["coal_production_st"]) for r in rows("msha_production_by_mine.csv") if r["year"] == "2026" and r["quarter"] == "3"}
S_MSHA = round(q3["Blue Creek"] / sum(q3.values()), 3)          # Blue Creek's share of Q3 2026 production, MSHA
bounds = {s: legacy - bc["q3_2026_cost_reduction_per_st"] / s for s in (S_MSHA, 0.45)}
print(f"Blue Creek share of Q3 2026 production (MSHA) {S_MSHA:.1%}. Legacy mines about ${legacy:.2f}/st; Blue Creek ${bounds[S_MSHA]:.2f} (s={S_MSHA:.1%}) to ${bounds[0.45]:.2f} (s=45%);"
      f" gap ${legacy-bounds[0.45]:.1f}-${legacy-bounds[S_MSHA]:.1f}")
NET_Q3 = 108.02


def irr(flows):
    lo, hi = -0.99, 1.0
    for _ in range(200):
        mid = (lo + hi) / 2
        npv = sum(f / (1 + mid) ** i for i, f in enumerate(flows))
        lo, hi = (mid, hi) if npv > 0 else (lo, mid)
    return mid


out = []
cases = [("Q3 2026 index $155/st", 155.0), ("reserve deck low $168/mt", 168 * ST_PER_MT),
         ("reserve deck high $209/mt", 209 * ST_PER_MT), ("index at 79% of $225 PLV", 0.79 * 225),
         ("broker median $202.5/mt at 69%", 0.69 * 202.5 * ST_PER_MT)]
for label, idx in cases:
    net = idx - PAC_GAP
    for s, c0 in bounds.items():
      for sga_on in (True, False):   # False = incremental view: Blue Creek adds no overhead
        cost = c0 + COST_VAR * (net - NET_Q3)
        ebitda = TONS * (net - cost - (SGA_PER_ST if sga_on else 0))
        tax = TAX * max(0, ebitda - TONS * dep)
        fcf = ebitda - TONS * CAPEX_PER_ST - tax
        n = int(round(life))
        r = irr([-CAPITAL] + [fcf] * n) if fcf * n > CAPITAL else None   # no IRR if the capital never comes back
        rs = f"{100*r:5.1f}%" if r is not None else "never paid back"
        out.append([label, "with SG&A" if sga_on else "incremental", round(idx, 2), round(net, 2), s, round(cost, 2), round(ebitda, 1), round(fcf, 1),
                    round(100 * fcf / CAPITAL, 1), round(100 * r, 1) if r is not None else ""])
        print(f"{label:28s} {'SG&A ' if sga_on else 'incr.'} netback ${net:6.2f}  cost ${cost:5.2f} (s={s:.0%})  EBITDA ${ebitda:5.1f}m  FCF ${fcf:5.1f}m"
              f"  cash yield {100*fcf/CAPITAL:4.1f}%  {n}-yr IRR {rs}")
save("blue_creek_returns.csv", ["case", "view", "east_coast_index_per_st", "pacific_netback", "bc_share", "bc_cost",
                                "ebitda_musd", "fcf_musd", "fcf_yield_on_capital_pct", "irr_pct"], out)
print(f"Reserve life {life:.1f} years at {TONS}m st; depreciation ${dep:.2f}/st; reserve deck ${168*ST_PER_MT:.0f}-${209*ST_PER_MT:.0f}/st")
json.dump({"legacy": legacy, "bc_cost": bounds, "life": life, "rows": out, "capital": CAPITAL},
          open(os.path.join(RESULTS, "blue_creek_summary.json"), "w"), indent=1)
