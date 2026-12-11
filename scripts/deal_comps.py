# Precedent deals in steelmaking coal, per ton of reserves and per ton of annual output, against Warrior today.
# Only deals where I found the terms in a primary or company source; reserves and output only where stated.
# Warrior: EV from Seeking Alpha (seen 11 Dec 2026); reserves are the 10-K reserves less 2026 output and output is
# MSHA's last four quarters (data/peer_surface_inputs.csv), converted to metric tons.
import json
import os
from common import rows, save, RESULTS, ST_PER_MT

D = list(rows("deal_comps.csv"))
cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
ps = {r["item"]: float(r["value"]) for r in rows("peer_surface_inputs.csv") if r["ticker"] == "HCC" and r["item"] in ("life_tons", "tons")}
ev = cons[("HCC", "tev_musd", "latest")]
res_mt, out_mt = ps["life_tons"] * ST_PER_MT, ps["tons"] * ST_PER_MT
out = []
for d in D:
    lo, hi = float(d["value_low_musd"]), float(d["value_high_musd"])
    r = float(d["reserves_mt"]) if d["reserves_mt"] else None
    p = float(d["output_mtpa"]) if d["output_mtpa"] else None
    line = f"{d['deal']}: ${lo:,.0f}m-${hi:,.0f}m"
    row = [d["deal"], lo, hi, "", "", "", ""]
    if r:
        row[3:5] = [round(lo / r, 1), round(hi / r, 1)]
        line += f", ${lo/r:.1f}-${hi/r:.1f} per ton of reserves"
    if p:
        row[5:7] = [round(lo / p), round(hi / p)]
        line += f", ${lo/p:.0f}-${hi/p:.0f} per annual ton"
    print(line)
    out.append(row)
print(f"Warrior: EV ${ev:,.0f}m, reserves {res_mt:.1f} Mt, output {out_mt:.1f} Mt a year: ${ev/res_mt:.1f} per ton of reserves, ${ev/out_mt:.0f} per annual ton")
wh = [d for d in D if d["deal"].startswith("Whitehaven")][0]
p, lo, hi = float(wh["output_mtpa"]), float(wh["value_low_musd"]), float(wh["value_high_musd"])
ps_all = {r["item"]: float(r["value"]) for r in rows("peer_surface_inputs.csv") if r["ticker"] == "HCC"}
net_cash = ps_all["cash"] - ps_all["debt"]
at = [(x / p * out_mt + net_cash) / ps_all["shares_m"] for x in (lo, hi)]
print(f"Warrior at Whitehaven's price per annual ton: ${at[0]:.2f}-${at[1]:.2f} a share")
save("deal_comps.csv", ["deal", "value_low_musd", "value_high_musd", "per_reserve_t_low", "per_reserve_t_high", "per_annual_t_low", "per_annual_t_high"], out)
json.dump({"rows": out, "hcc_per_reserve": ev / res_mt, "hcc_per_annual": ev / out_mt, "hcc_at_whitehaven": at}, open(os.path.join(RESULTS, "deal_comps.json"), "w"), indent=1)
