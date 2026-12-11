# Earnings and free cash flow for 2027 and 2028, on the same numbers as model_and_scenarios.py's quarterly roll:
# D&A at the Q3 2026 run rate ($68.1m a quarter), net interest at the 9M 2026 pace, 14% tax, sustaining capex at
# the model's $/ton, working capital flat. Paths: SGX futures (2027 average, early-2028 contracts) and the brokers'
# median, and the public deck (median of futures, KPMG, REQ and Westpac), all at 69% High Vol A. Free cash flow yield on the 10 Dec 2026 market cap; the regular dividend is
# $0.08 a quarter, and anything above it is what a special could come from.
import json
import os
import mine_by_mine as MB
import scenario_tree as ST
from common import rows, save, RESULTS

cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
mm = json.load(open(os.path.join(RESULTS, "model_summary.json")))
DA, INT, TAX, SH = 4 * mm["da_q"], 4 * mm["int_q"], 0.14, MB.SH
MCAP = MB.PRICE * SH
REG = 4 * 0.08 * SH
sched = dict(MB.schedule(MB.BASE_RES))
out = []
for y in (2027, 2028):
    for name, deck in (("futures", "fwd:236"), ("brokers", "kpmg:202.5"), ("public deck", "pub:214")):
        f = ST.flow(y, sched[y], 0.69, deck)
        rev, eb = sum(v[0] for v in f.values()), sum(v[1] for v in f.values())
        ebt = eb - DA + INT
        ni = ebt - TAX * max(ebt, 0)
        tons = sum(sched[y].values())
        capex = MB.CAPEX_PER_ST * tons
        fcf = ni + DA - capex
        out.append([y, name, round(ST.deck(deck, y), 1), round(rev), round(eb), round(ni / SH, 2), round(fcf), round(100 * fcf / MCAP, 1),
                    round((fcf - REG) / SH, 2)])
        print(f"{y} on {name} (PLV ${ST.deck(deck, y):.0f}/mt): revenue ${rev:,.0f}m, EBITDA ${eb:,.0f}m, EPS ${ni/SH:.2f},"
              f" FCF ${fcf:,.0f}m ({100*fcf/MCAP:.1f}% yield), after the regular dividend ${(fcf-REG)/SH:.2f} a share")
c = (cons[("HCC", "revenue_musd", "FY2027")], cons[("HCC", "ebitda_musd", "FY2027")], cons[("HCC", "eps", "FY2027")])
print(f"Consensus 2027: revenue ${c[0]:,.0f}m, EBITDA ${c[1]:,.0f}m, EPS ${c[2]:.2f}")
assert abs(out[1][5] - round(mm["eps27"], 2)) < 0.011, "2027 brokers EPS must match model_and_scenarios.py"
save("estimates.csv", ["year", "path", "plv_usd_mt", "revenue_musd", "ebitda_musd", "eps", "fcf_musd", "fcf_yield_pct", "fcf_after_regular_per_share"], out)
json.dump({"rows": out, "consensus_2027": c}, open(os.path.join(RESULTS, "estimates.json"), "w"), indent=1)
