# Warrior and Alpha on the same broker price distribution and the same simple method, so the comparison is like
# for like. Each company's realized price moves in proportion to premium low-vol from its Q3 2026 ratio; cash cost
# is 10% (or 25%) variable with price, escalated at breakeven inflation; tons at the run rate until reserves run out.
# The simple method holds each company's mix constant, so for Warrior it ignores Mine 7 depleting first.
# The difference between this and scenario_tree.py is the Mine 7 effect.
import json
import os
import mine_by_mine as MB
import scenario_tree as ST
from common import rows, save, RESULTS, ST_PER_MT

p = {}
for r in rows("peer_inputs.csv"):
    p.setdefault(r["ticker"], {})[r["item"]] = float(r["value"])
PLV0 = p["both"]["plv_q3_2026_per_st"]
INFL, RATE = MB.INFL, MB.CAPM


def nav(t, var, deck_name):
    c = p[t]
    ratio = c["realized_q3_2026_per_st"] / PLV0
    life = c["reserves_mst"] / c["tons_mst"]
    pv, y = 0.0, 2027
    left = c["reserves_mst"]
    while left > 1e-6:
        q = min(c["tons_mst"], left)
        left -= q
        esc = (1 + INFL) ** (y - 2026)
        price = ratio * ST.deck(deck_name, y) * ST_PER_MT
        cost = (c["cash_cost_q3_2026_per_st"] * (1 - var) + var * c["cash_cost_q3_2026_per_st"] * price / c["realized_q3_2026_per_st"] / esc) * esc
        e = q * (price - cost) - c["sga_musd"] * esc * q / c["tons_mst"]
        f = e - c["capex_musd"] * esc * q / c["tons_mst"]
        f -= c["tax_rate"] * max(0.0, f)
        pv += max(0.0, f) / (1 + RATE) ** (y - 2026)
        y += 1
    return pv, life


out = {}
for var in (0.10, 0.25):
    for t in ("HCC", "AMR"):
        navs = [nav(t, var, f"kpmg:{v}")[0] for v in ST.BROKERS.values()]
        n = sum(navs) / len(navs)
        spot = nav(t, var, "spot")[0]
        ratio = p[t]["tev_musd"] / n if n > 1 else float("inf")
        out[(t, var)] = (n, ratio, spot, p[t]["tev_musd"] / spot)
        print(f"{t} cost {int(var*100)}% variable: NAV of the mines on brokers ${n:,.0f}m, EV/NAV {ratio:.2f}x;"
              f" on spot ${spot:,.0f}m, EV/NAV {p[t]['tev_musd']/spot:.2f}x; reserve life {nav(t, var, 'spot')[1]:.1f} years")
detailed = json.load(open(os.path.join(RESULTS, "tree_summary.json")))
mines = sum(detailed["parts"].values())
print(f"Warrior's detailed model (Mine 7 depleting first) values the mines at ${mines:,.0f}m on the same brokers: EV/NAV {p['HCC']['tev_musd']/mines:.2f}x")
save("peer_same_deck.csv", ["ticker", "cost_var", "nav_brokers", "ev_to_nav_brokers", "nav_spot", "ev_to_nav_spot"],
     [[t, v, round(a), (round(b, 2) if b != float("inf") else "n/a"), round(c), round(d, 2)] for (t, v), (a, b, c, d) in out.items()])
json.dump({f"{t}_{v}": [x if x != float("inf") else None for x in vals] for (t, v), vals in out.items()} | {"hcc_detailed_mines": mines},
          open(os.path.join(RESULTS, "peer_same_deck.json"), "w"), indent=1)
