# Does the cost and EBITDA engine in mine_by_mine.py reproduce a year that actually happened?
# 2025 is out of sample: the fixed costs were calibrated on 9M 2026, and the legacy/Blue Creek split on the
# Q3 2026 call. I give the engine 2025's actual net price and tons sold and the 2025 MSHA mine mix, and compare
# its cash cost and adjusted EBITDA with what Warrior reported. Then the same for 9M 2026 (in sample, as a check).
# It also shows what the bear case asks for against what 2025 actually delivered.
import json
import os
import mine_by_mine as MB
from common import rows, ST_PER_MT, RESULTS

a = {r["item"]: float(r["value"]) for r in rows("actuals_2025.csv")}
ms = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
ann = {r[0]: r for r in ms["annual"]}


def engine(net, tons_kst, bc_share):
    fixed = MB.LEG_FIXED * (1 - bc_share) + MB.BC_FIXED * bc_share
    cost = fixed + MB.V.COST_VAR * net
    ebitda = (net - cost) * tons_kst / 1000 - MB.SGA_PER_ST * tons_kst / 1000
    return cost, ebitda


out = {}
bc25 = ann[2025][3] / ann[2025][4]
c, e = engine(a["net_price_per_st"], a["tons_sold_kst"], bc25)
out["2025"] = [c, e]
print(f"2025 (out of sample): Blue Creek {bc25:.1%} of MSHA production. Cash cost model ${c:.2f} vs actual ${a['cash_cost_per_st']:.2f}"
      f" ({100*(c/a['cash_cost_per_st']-1):+.1f}%); adjusted EBITDA model ${e:.1f}m vs actual ${a['adjusted_ebitda_musd']:.1f}m"
      f" ({100*(e/a['adjusted_ebitda_musd']-1):+.1f}%)")
bc26 = ann[2026][3] / ann[2026][4]
c, e = engine(a["net_price_9m_2026_per_st"], a["tons_sold_9m_2026_kst"], bc26)
out["9m2026"] = [c, e]
print(f"9M 2026 (in sample): Blue Creek {bc26:.1%}. Cash cost model ${c:.2f} vs actual ${a['cash_cost_9m_2026_per_st']:.2f};"
      f" adjusted EBITDA model ${e:.1f}m vs actual ${a['adjusted_ebitda_9m_2026_musd']:.1f}m ({100*(e/a['adjusted_ebitda_9m_2026_musd']-1):+.1f}%)")

# what the bear case asks for: 2027 mix at PLV $200/mt and 69%
t27 = dict(MB.schedule(MB.BASE_RES))[2027]
tons, rev, eb, f, _ = MB.year_flow(2027, t27, 0.69, plv_override=200)
print(f"Bear case net price ${rev/tons:.2f}/st and EBITDA ${eb:.0f}m on {tons:.2f}m st, against 2025's actual"
      f" ${a['net_price_per_st']:.2f} and ${a['adjusted_ebitda_musd']:.1f}m on {a['tons_sold_kst']/1000:.2f}m st")
out["bear"] = [rev / tons, eb]
json.dump(out, open(os.path.join(RESULTS, "backtest_summary.json"), "w"), indent=1)
