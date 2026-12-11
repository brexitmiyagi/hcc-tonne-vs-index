# Alpha Metallurgical valued property by property on the same deck as Warrior, so the group comparison is like for
# like instead of a corrected simple method. Inputs are each FY2025 technical report summary's Table 1-4 (life-of-mine
# tons, revenue, EBITDA, capital, and annual tons for 2026-2030); after 2030 a property keeps its 2030 rate until its
# life-of-mine tons run out. Power Mountain has resources only (an initial assessment), so it's left out.
# Prices: each property's TRS revenue per ton is scaled by its price driver. The reports price low-vol at $191 and
# High Vol A at $183 a short ton on an East Coast basis. Low- and mid-vol properties move with premium low-vol (PLV/191);
# high-vol properties move with High Vol A (relativity x PLV / 183); mixed properties are half and half.
# Costs: cash cost per ton = (revenue - EBITDA)/tons at the report's prices, 10% of it moving with price, escalated
# at breakeven inflation; capital per ton from the report; Alpha's 2027 SG&A guidance ($56m) on top; 21% tax on
# EBITDA less capital (a simplification). Asset retirement obligations are left out, which flatters Alpha.
# Same settings as Warrior's like-for-like figure: public deck to 2030, then a flat real long-term price, High Vol A
# flat at 69%, 8.30%, no real escalation.
import json
import os
import scenario_tree as ST
import peer_surface as PS
from common import rows, save, RESULTS, ST_PER_MT

P = list(rows("alpha_trs_properties.csv"))
SGA, TAX, VAR = PS.P["AMR"]["sga"], 0.21, 0.10
LV_TRS, HVA_TRS = 191.0, 183.0


def schedule(p):
    left = float(p["lom_tons_k"]) / 1000 - float(p["y2025q4_k"]) / 1000
    out, y = [], 2026
    while left > 1e-6 and y < 2080:
        q = float(p[f"y{y}_k"]) / 1000 if y <= 2030 else float(p["y2030_k"]) / 1000
        q = min(q, left)
        left -= q
        out.append((y, q))
        y += 1
    return out


def driver(kind, y, L, rel):
    plv = ST.deck(f"pub:{L}", y) * ST_PER_MT
    lv = plv / LV_TRS
    hv = rel * plv / HVA_TRS
    return {"low": lv, "high": hv, "mixed": 0.5 * (lv + hv)}[kind]


def nav(L, rel=0.69, rate=ST.CAPM, by=False, idle=False):
    tot, per = 0.0, {}
    for p in P:
        tons = float(p["lom_tons_k"])
        rev_t = float(p["revenue_k"]) / tons
        cost_t = (float(p["revenue_k"]) - float(p["ebitda_k"])) / tons
        capex_t = float(p["capex_k"]) / tons
        pv = 0.0
        for y, q in schedule(p):
            esc = (1 + ST.INFL) ** (y - 2026)
            px = rev_t * driver(p["product_driver"], y, L, rel)
            c = cost_t * (1 - VAR) * esc + VAR * cost_t * px / rev_t
            e = q * (px - c)
            f = e - q * capex_t * esc
            f -= TAX * max(0.0, f)
            pv += f / (1 + rate) ** (y - 2026)
        if idle:
            pv = max(0.0, pv)    # a property worth less than nothing gets shut (closure costs ignored)
        per[p["property"]] = pv
        tot += pv
    sga = sum(SGA * (1 + ST.INFL) ** (y - 2026) * (1 - TAX) / (1 + rate) ** (y - 2026) for y in range(2026, 2046))
    tot -= sga
    return (tot, per, sga) if by else tot


ev = PS.met_ev("AMR")
lo, hi = 100.0, 600.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if nav(m) < ev else (lo, m)
need = (lo + hi) / 2
lo, hi = 100.0, 600.0
for _ in range(60):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if nav(m, idle=True) < ev else (lo, m)
need_idle = (lo + hi) / 2
tot, per, sga = nav(229.0, by=True)
print(f"Alpha EV ${ev:,.0f}m. Property by property at the $229 anchor: " + ", ".join(f"{k} ${v:,.0f}m" for k, v in per.items())
      + f"; less SG&A ${sga:,.0f}m = ${tot:,.0f}m")
print(f"Alpha's EV needs ${need:.0f}/mt long term on this method, ${need_idle:.0f} if loss-making properties can be shut at no cost"
      f" (Warrior on its own mine-by-mine model, same settings: $252)")
save("alpha_mine_by_mine.csv", ["property", "pv_at_229_musd"], [[k, round(v, 1)] for k, v in per.items()])
json.dump({"ev": ev, "need": need, "need_idle": need_idle, "pv_229": tot, "per": per, "sga_pv": sga}, open(os.path.join(RESULTS, "alpha_mine_by_mine.json"), "w"), indent=1)
