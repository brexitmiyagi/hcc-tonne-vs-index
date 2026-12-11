# The long-term premium low-vol price (real 2026 $/mt) each US met coal stock implies, as a surface across
# US High Vol A relativity, on one method for all five. Prices follow the brokers' median path to 2030 (or the
# SGX futures to 2028), then a flat real long-term price. Each company's realized price is a basket of premium
# low-vol and High Vol A at its own mix, scaled to its Q3 2026 realization. Each gets its own discount rate: the
# All discounted at the same 8.30% CAPM rate, so the table is a ranking. wacc() shows each company's own
# leverage-adjusted rate (group median asset beta relevered at its own debt) as a sensitivity only.
# Peabody and Core also mine thermal coal. Their met value is enterprise value less thermal valued at 3x, 4x or
# 5x run-rate EBITDA (less Peabody's reclamation liability). Coronado is left out (see README).
import os
import json
import math
from statistics import median
import scenario_tree as ST
from common import rows, save, RESULTS, ST_PER_MT

INFL, RF, ERP, KD, TX = ST.INFL, 0.0501, 0.0462, 0.08, 0.21
PLV_Q3, HVA_Q3 = 225.0, 155.0       # $/short ton, Warrior's Q3 2026 call
KP = {2027: 228.0, 2028: 220.0, 2029: 221.0, 2030: 223.0}
P = {}
for r in rows("peer_surface_inputs.csv"):
    try:
        P.setdefault(r["ticker"], {})[r["item"]] = float(r["value"])
    except ValueError:
        pass
T = ["HCC", "AMR", "METC", "CNR", "BTU"]


def equity(t):
    c = P[t]
    if t == "METC":
        return c["shares_a_m"] * c["price_a"] + c["shares_b_m"] * c["price_b"]
    return c["shares_m"] * c["price"]


def net_debt(t):
    c = P[t]
    return c["net_debt"] if "net_debt" in c else c["debt"] - c["cash"]


def gross_debt(t):
    c = P[t]
    return c.get("debt", max(0.0, c.get("net_debt", 0.0)))


asset = {t: P[t]["beta24"] / (1 + (1 - TX) * gross_debt(t) / equity(t)) for t in T}
BA = median(asset.values())


def wacc(t):
    e, d = equity(t), gross_debt(t)
    bl = BA * (1 + (1 - TX) * d / e)
    ke = RF + bl * ERP
    return e / (e + d) * ke + d / (e + d) * KD * (1 - TX)


def met_ev(t, mult=4.0):
    ev = equity(t) + net_debt(t)
    if "nonmet_ebitda" in P[t]:
        ev -= mult * P[t]["nonmet_ebitda"] - P[t]["nonmet_liab"]
    return ev


def plv(y, L, path):
    if path == "fwd" and y <= 2028:
        return ST.FWD[y]
    if path == "kpmg" and y <= 2030:
        return KP[y]
    return L * (1 + INFL) ** (y - 2026)


def nav(t, L, rel, path="kpmg", rate=None, var=0.10):
    c = P[t]
    rate = rate or ST.CAPM    # one rate for everything: the 8.30% CAPM rate used for Warrior
    k = c["realized_q3"] / (c["w_low"] * PLV_Q3 + (1 - c["w_low"]) * HVA_Q3)
    left, y, pv = c["life_tons"], 2027, 0.0
    while left > 1e-6:
        q = min(c["tons"], left)
        left -= q
        esc = (1 + INFL) ** (y - 2026)
        idx = k * (c["w_low"] + (1 - c["w_low"]) * rel) * plv(y, L, path) * ST_PER_MT
        fq = min(c["fixed_2027_tons"], q) if y == 2027 else 0.0
        rev = fq * c["fixed_2027_price"] + (q - fq) * idx
        price = rev / q
        cost = (c["cost_q3"] * (1 - var) + var * c["cost_q3"] * price / esc / c["realized_q3"]) * esc
        f = rev - q * cost - (c["sga"] + c["capex"]) * esc * q / c["tons"]
        f -= c["tax"] * max(0.0, f)
        pv += f / (1 + rate) ** (y - 2026)
        y += 1
    return pv


def implied(t, rel=0.69, path="kpmg", mult=4.0, var=0.10, rate=None):
    target = met_ev(t, mult)
    lo, hi = 0.0, 1500.0
    if nav(t, hi, rel, path, rate, var) < target:
        return float("inf")
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if nav(t, m, rel, path, rate, var) < target else (lo, m)
    return (lo + hi) / 2


RELS = (0.60, 0.69, 0.79, 0.90)
if __name__ == "__main__":
    print(f"Group median asset beta {BA:.3f}")
    out = []
    for t in T:
        print(f"{t}: equity ${equity(t):,.0f}m, EV ${equity(t)+net_debt(t):,.0f}m, met EV at 4x thermal ${met_ev(t):,.0f}m,"
              f" asset beta {asset[t]:.2f}, WACC {wacc(t)*100:.2f}%")
    surf = {}
    for t in T:
        row = [implied(t, r) for r in RELS]
        fwd = implied(t, 0.69, "fwd")
        lo_hi = (implied(t, 0.69, mult=5.0), implied(t, 0.69, mult=3.0)) if "nonmet_ebitda" in P[t] else (None, None)
        flex = implied(t, 0.69, var=0.25)
        surf[t] = {"rels": row, "fwd": fwd, "mult": lo_hi, "flex": flex, "wacc": wacc(t)}
        extra = f"; thermal at 5x/3x: ${lo_hi[0]:.0f}/${lo_hi[1]:.0f}" if lo_hi[0] else ""
        print(f"{t}: " + ", ".join(f"{int(r*100)}% ${v:.0f}" for r, v in zip(RELS, row))
              + f"; after the futures ${fwd:.0f}; 25% variable cost ${flex:.0f}{extra}")
        out.append([t, round(wacc(t) * 100, 2)] + [round(v) for v in row] + [round(fwd), round(flex),
                   (round(lo_hi[0]) if lo_hi[0] else ""), (round(lo_hi[1]) if lo_hi[1] else "")])
    el = {}
    for t in T:
        L = implied(t, 0.69)
        el[t] = (math.log(nav(t, L * 1.01, 0.69)) - math.log(nav(t, L * 0.99, 0.69))) / math.log(1.01 / 0.99)
    print("Value moves per 1% on the long-term price, at each company's implied price: " + ", ".join(f"{t} {v:.1f}%" for t, v in el.items()))
    base_capex = P["METC"]["capex"]
    cx = {}
    for v in (5, 20):
        P["METC"]["capex"] = P["METC"]["tons"] * v
        cx[v] = implied("METC", 0.69)
    P["METC"]["capex"] = base_capex
    hcc83 = implied("HCC", 0.69, rate=0.083)
    print(f"Warrior on this simple method at the 8.30% CAPM rate: ${hcc83:.0f} (the mine-by-mine model needs $252)")
    print(f"Ramaco with capex at $5 or $20 a ton instead of my $11.4: ${cx[5]:.0f} or ${cx[20]:.0f}")
    save("peer_surface.csv", ["ticker", "wacc_pct"] + [f"rel_{int(r*100)}" for r in RELS] + ["after_futures", "cost_25pct_var", "thermal_5x", "thermal_3x"], out)
    json.dump({"asset_beta": BA, "surf": surf, "elasticity": el, "metc_capex": cx, "hcc_simple_830": hcc83}, open(os.path.join(RESULTS, "peer_surface.json"), "w"), indent=1)
