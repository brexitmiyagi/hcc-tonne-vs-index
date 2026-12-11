# Enterprise value against the NPVs each company's own technical reports give its mines. Not like for like:
# Warrior's reports discount at 9% with prices escalating to about $290/t; Alpha's at 15.8% with flat port prices.
from common import rows, save

npv = {(r["company"], r["item"]): float(r["value"]) for r in rows("peer_trs_npv.csv")}
cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
out = []
for t in ("HCC", "AMR"):
    ev = cons[(t, "tev_musd", "latest")] / 1000
    n = npv[(t, "trs_npv_sum_busd")]
    out.append([t, ev, n, round(ev / n, 2), npv[(t, "trs_discount_rate_pct")]])
    print(f"{t}: EV ${ev:.2f}bn / own-report NPV ${n:.2f}bn = {ev/n:.2f}x (reports discount at {npv[(t,'trs_discount_rate_pct')]}%)")
save("peer_nav.csv", ["ticker", "ev_busd", "trs_npv_busd", "ev_to_npv", "trs_discount_pct"], out)
