# Mine-by-mine cash flow value. Each mine runs at its actual MSHA run rate until its 10-K reserves
# (31 Dec 2025) are gone, so the mix moves as Mine 7 depletes and the company ends up selling only High Vol A.
# The ~48 Mt of new federal lease reserves are NOT added on top: the Mine No. 4 technical report says the leases
# added about 15 Mt to its reserves, and Blue Creek's reserves rose from 69.0 to 89.2 Mt in 2025, so the leases
# look to be inside the 179.3 Mt already.
#
# Short tons throughout. Reserves are in metric tons in the 10-K and are converted here.
# Run rates: the last four quarters of MSHA production (msha_check.py). 2026 output: 9M 2026 annualized.
# Prices per bucket, the same buckets as discount_anatomy.py:
#   Mine 7 premium low-vol  -> PLV, as in discount_anatomy.py (Warrior's reserve deck uses 98%)
#   Atlantic High Vol A     -> East Coast High Vol A index (relativity x PLV); 13% of tons, the Q3 2026 share
#   Pacific High Vol A      -> the index less the Q3 2026 gap of $46.98/st (discount_anatomy.py), held flat
# Costs: a fixed part per mine plus 10% of net price. Blue Creek's fixed part is $18/st under the legacy mines
# (blue_creek_returns.py bounds the gap at $17.8-21.1; I use the low end). Calibrated so that at the 9M 2026
# MSHA mix the blend is $83.60, the fixed part that reproduces the 9M 2026 cash cost of $97.89.
# Prices and costs are flat, so the cash flows are in today's dollars. They are discounted at a real rate:
# the nominal rate less 10-year breakeven inflation (FRED T10YIE), (1 + r) / (1 + i) - 1.
# SG&A and capex scale with tons. While Mine 7 runs, all mines run and a company year that loses cash
# counts as zero. After Mine 7, each mine is costed on its own and one that loses cash after capex and tax idles
# that year instead of running at a loss (closure cost is in the ARO).
# The ARO ($64.5m at 30 Sep 2026, 10-Q) comes off at today's carrying value.
import json
import os
import valuation as V
from common import rows, save, RESULTS, ST_PER_MT

m = V.m
SH = m["diluted_shares_q3_2026_thousands"] / 1000
PRICE = m["price_close_2026_12_10"]
s = json.load(open(os.path.join(RESULTS, "valuation_summary.json")))
CAPM, HIST = s["capm"], s["hist_median"]
ARO = 64.5

res = {r["mine"]: r for r in rows("reserves_by_mine.csv")}
msha = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
RATE = {k: msha["rates"][k]["last_four_quarters"] for k in ("Mine 7", "Mine 4", "Blue Creek")}
OUT_2026 = {k: msha["rates"][k]["annualized_9m_2026"] for k in ("Mine 7", "Mine 4", "Blue Creek")}
TONS_27 = sum(RATE.values())
ATLANTIC_SHARE = 0.13                                              # Q3 2026 split (discount_anatomy.py)
PAC_GAP = 46.98                                                    # East Coast index less Pacific netback, Q3 2026
M7_PLV = 1.00   # same as discount_anatomy.py, which the Pacific gap is backed out with (reserve deck uses 98%)
GAP_BC = 18.0
BC_SHARE_9M = OUT_2026["Blue Creek"] / sum(OUT_2026.values())
LEG_FIXED = V.COST_FIXED + GAP_BC * BC_SHARE_9M
BC_FIXED = LEG_FIXED - GAP_BC
CAPEX_PER_ST = V.CAPEX / 14.5
DA_PER_ST = V.DA_TAX / 14.5
SGA_PER_ST = V.SGA / 14.5
INFL = m["breakeven_inflation_10y_pct"] / 100


def real(r):
    return (1 + r) / (1 + INFL) - 1


def schedule(with_resources=False, extra_m7_mt=0.0):
    left = {k: float(res[k]["reserves_mt"]) / ST_PER_MT - OUT_2026[k] for k in RATE}
    left["Mine 7"] += extra_m7_mt / ST_PER_MT
    if with_resources:
        left["Blue Creek"] += float(res["Blue Creek"]["resources_mt"]) / ST_PER_MT
    out, y = [], 2027
    while any(v > 1e-6 for v in left.values()):
        t = {}
        for k in RATE:
            t[k] = min(RATE[k], max(left[k], 0))
            left[k] -= t[k]
        out.append((y, t))
        y += 1
    return out


def year_flow(y, t, rel, plv_override=None):
    # While Mine 7 runs, all three mines run the way Warrior runs them today and a loss-making year counts as
    # zero for the company. After Mine 7, each mine is costed on its own and one that loses cash idles that year.
    together = t["Mine 7"] > 0
    plv = (plv_override or V.plv_mt(y)) * ST_PER_MT
    idx = rel * plv
    hva = t["Mine 4"] + t["Blue Creek"]
    atl = min(ATLANTIC_SHARE * TONS_27, hva)
    hva_px = (atl * idx + (hva - atl) * (idx - PAC_GAP)) / hva if hva else 0   # High Vol A tons share the Atlantic/Pacific mix
    price = {"Mine 7": M7_PLV * plv, "Mine 4": hva_px, "Blue Creek": hva_px}
    fixed = {"Mine 7": LEG_FIXED, "Mine 4": LEG_FIXED, "Blue Creek": BC_FIXED}
    tons = rev = ebitda = fcf = m7 = 0.0
    for k, q in t.items():
        if q <= 0:
            continue
        r = q * price[k]
        e = r - q * fixed[k] - V.COST_VAR * r - (V.E45X_PER_ST * q if y > 2029 else 0) - SGA_PER_ST * q
        f = e - CAPEX_PER_ST * q - V.TAX * max(0.0, e - DA_PER_ST * q)
        if f <= 0 and not together:
            continue
        tons += q; rev += r; ebitda += e; fcf += f
        m7 += q if k == "Mine 7" else 0
    return tons, rev, ebitda, max(0.0, fcf), m7 / tons if tons else 0


def value(rate, path, with_resources=False, plv=None, extra_m7_mt=0.0, gap=None):
    # rate is nominal; flat-price cash flows are discounted at the matching real rate
    global PAC_GAP
    keep = PAC_GAP
    if gap is not None:
        PAC_GAP = gap
    rr = real(rate)
    pv = sum(year_flow(y, t, path(y), plv)[3] / (1 + rr) ** (y - 2026)
             for y, t in schedule(with_resources, extra_m7_mt))
    PAC_GAP = keep
    nc = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] \
        - m["senior_notes_musd"] - m["finance_leases_musd"]
    return (pv + nc - ARO) / SH


stays = lambda y: 0.69
recovers = lambda y: 0.69 + 0.10 * min(max(y - 2027, 0), 2) / 2


BASE_RES = True   # base case mines Blue Creek's 54.0 Mt of resources after its reserves (judgement, stated)


def blended(rate, **kw):
    kw.setdefault("with_resources", BASE_RES)
    return 0.5 * value(rate, stays, **kw) + 0.5 * value(rate, recovers, **kw)


def solve(f, target, lo, hi, rising=True):
    for _ in range(200):
        mid = (lo + hi) / 2
        if (f(mid) < target) == rising:
            lo = mid
        else:
            hi = mid
    return mid


if __name__ == "__main__":
    print(f"Fixed cost per st: legacy mines ${LEG_FIXED:.2f}, Blue Creek ${BC_FIXED:.2f}")
    table = []
    for y, t in schedule():
        tons, rev, e, f, m7 = year_flow(y, t, 0.69)
        table.append([y, round(t["Mine 7"], 2), round(t["Mine 4"], 2), round(t["Blue Creek"], 2), round(tons, 2),
                      round(100 * m7, 1), round(rev / tons if tons else 0, 2), round(e, 1), round(f, 1)])
        print(f"  {y}: M7 {t['Mine 7']:4.2f} M4 {t['Mine 4']:4.2f} BC {t['Blue Creek']:4.2f} = {tons:5.2f}m st;"
              f" low-vol {100*m7:4.1f}%  net ${rev/tons if tons else 0:6.2f}/st  EBITDA ${e:6.1f}m  FCF ${f:6.1f}m")
    save("mine_by_mine_69.csv", ["year", "mine7_mst", "mine4_mst", "blue_creek_mst", "total_mst", "low_vol_share_pct",
                                 "net_per_st", "ebitda_musd", "fcf_musd"], table)
    last7 = max(y for y, t in schedule() if t["Mine 7"] > 0)
    print(f"Mine 7 reserves run out in {last7}; the reserve life (base, reserves only) ends {schedule()[-1][0]}")

    vs, vr = value(CAPM, stays, BASE_RES), value(CAPM, recovers, BASE_RES)
    vb = 0.5 * vs + 0.5 * vr
    vres = blended(CAPM, with_resources=False)
    gaps = {g: 0.5 * value(CAPM, stays, BASE_RES, gap=g) + 0.5 * value(CAPM, recovers, BASE_RES, gap=g) for g in (36.98, 56.98)}
    print(f"Pacific gap $10 narrower: ${gaps[36.98]:.2f}; $10 wider: ${gaps[56.98]:.2f}")
    nominal = 0.5 * sum(sum(year_flow(y, t, p(y))[3] / (1 + CAPM) ** (y - 2026) for y, t in schedule(BASE_RES)) for p in (stays, recovers))
    nc_ = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] - m["senior_notes_musd"] - m["finance_leases_musd"]
    v_nom = (nominal + nc_ - ARO) / SH
    print(f"Same flat cash flows discounted at the nominal {100*CAPM:.2f}% (the mistake in my earlier version): ${v_nom:.2f}")
    print(f"\nAt CAPM {100*CAPM:.2f}% nominal ({100*real(CAPM):.2f}% real), reserves plus Blue Creek resources: stays 69% ${vs:.2f}, recovers to 79% ${vr:.2f},"
          f" 50/50 ${vb:.2f} (after the ${ARO}m ARO); reserves only ${vres:.2f}")

    ext = 0.5 * value(CAPM, stays, BASE_RES, extra_m7_mt=20) + 0.5 * value(CAPM, recovers, BASE_RES, extra_m7_mt=20)
    ext40 = 0.5 * value(CAPM, stays, BASE_RES, extra_m7_mt=40) + 0.5 * value(CAPM, recovers, BASE_RES, extra_m7_mt=40)
    print(f"If Mine 7 adds 20 Mt (about four more years) the 50/50 value is ${ext:.2f}; 40 Mt ${ext40:.2f}")
    implied = solve(lambda r: blended(r), PRICE, -0.5, 1.0, rising=False)
    votes, grid = [], []
    for name, r in (("CAPM", CAPM), ("own history", HIST), ("price-implied", implied)):
        v, hard, soft = blended(r), blended(r + 0.05), blended(max(r - 0.05, 0.001))
        vote = "SELL" if PRICE > soft else ("BUY" if PRICE < hard else "HOLD")
        votes.append(vote)
        grid.append([name, round(100 * r, 2), round(v, 2), round(hard, 2), round(soft, 2), vote])
        print(f"  {name:14s} {100*r:5.2f}%  value ${v:6.2f}  band ${hard:6.2f}-${soft:6.2f}  {vote}")
    save("mine_by_mine_rating.csv", ["rate_basis", "rate_pct", "value", "value_plus_5", "value_minus_5", "vote"], grid)

    target = vb * (1 + CAPM) - 4 * 0.08
    rel_priced = solve(lambda r: value(CAPM, lambda y: r, BASE_RES), PRICE, 0.3, 1.3)
    plv_priced = solve(lambda p: value(CAPM, stays, BASE_RES, plv=p), PRICE, 100, 400)
    per_pt = (value(CAPM, lambda y: 0.79, BASE_RES) - value(CAPM, lambda y: 0.69, BASE_RES)) / 10
    per_plv10 = (value(CAPM, stays, BASE_RES, plv=243) - value(CAPM, stays, BASE_RES, plv=233))
    print(f"12-month DCF target ${target:.2f}; price implies {100*rel_priced:.1f}% relativity at the deck,"
          f" or a flat PLV of ${plv_priced:.0f}/mt at 69%")
    print(f"One point of relativity ${per_pt:.2f}/share; $10/mt of flat PLV ${per_plv10:.2f}/share")
    print(f"Rating by majority: {max(set(votes), key=votes.count)} ({', '.join(votes)}); implied rate {100*implied:.2f}%")
    json.dump({"stays": vs, "recovers": vr, "blended": vb, "reserves_only": vres, "gap_narrow": gaps[36.98], "gap_wide": gaps[56.98], "nominal_mistake": v_nom, "real_capm": real(CAPM), "infl": INFL, "rate": RATE, "target": target,
               "votes": votes, "implied_rate": implied, "rel_priced": rel_priced, "plv_priced": plv_priced,
               "per_point": per_pt, "mine7_plus20": ext, "mine7_plus40": ext40, "per_plv10": per_plv10, "mine7_last_year": last7,
               "leg_fixed": LEG_FIXED, "bc_fixed": BC_FIXED, "grid": grid},
              open(os.path.join(RESULTS, "mine_by_mine_summary.json"), "w"), indent=1)
