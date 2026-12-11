# The rating model. Everything nominal: a price deck I can cite, costs escalated at 10-year breakeven inflation,
# discounted at the nominal 8.30% CAPM rate. Mines, run rates, reserves and cost levels come from mine_by_mine.py.
# Changes from mine_by_mine.py, after a critique of my own earlier version:
#   - no idling rule: all mines run as Warrior plans (its Mine No. 4 report runs Mine 4 to 2045); a company year
#     that loses cash after capex counts as zero
#   - the price distribution comes from 10 brokers' long-term forecasts in KPMG's June/July 2026 survey: the
#     survey's median nominal path to 2030, then each contributor's long-term real price (2026 dollars). Westpac's
#     November 2026 path and the 17 Nov 2026 spot held flat in real terms are shown as checks, not weighted
#   - Mine 7's life is a scenario, sized from its own reserve history (mine7_history.py)
# Sixty outcomes: 10 broker long-term prices x 2 relativity paths x 3 Mine 7 cases, each with a stated weight.
import json
import os
import mine_by_mine as MB
from common import rows, save, RESULTS, ST_PER_MT

m = MB.m
INFL, CAPM, HIST, PRICE, SH = MB.INFL, MB.CAPM, MB.HIST, MB.PRICE, MB.SH
kp = {r["item"]: float(r["value"]) for r in rows("broker_forecasts_kpmg.csv")}
BROKERS = {k.split("_")[-1]: v for k, v in kp.items() if k.startswith("lt_real")}
REAL_ESC = 0.0      # real cost escalation a year from 2031: lifts the long-term anchor and every mine's costs alike
                    # (to 2030 the public deck's forecasters set prices, so costs don't escalate in real terms before then)
PUB_ADD = {}        # one-off additions to the public deck by year (sensitivities)
M7_FACTOR = None    # Mine 7 price as a share of premium low-vol by year (None = always 100%)
NO_45X = False      # True = take the 45X credit out of 2027-2029 as well (it's in the 2026 cost base)
GRADE = 1.0         # divide broker prices by this to test "the brokers forecast a lower grade than premium low-vol"
IDLE = False        # True: any mine that loses cash in a year idles that year (management response)
ATL_FIRST = False   # True: the Atlantic High Vol A tons all come from Mine 4 (its traditional market) for the Mine 4 range
d = {}
for r in rows("price_decks.csv"):
    d.setdefault(r["deck"], {})[int(r["year"])] = float(r["plv_usd_per_mt"])


_fc = [r for r in rows("forward_curve.csv")]
FWD = {2027: sum(float(r["price_usd_mt"]) for r in _fc if r["expiry"].startswith("2027")) / 12,
       2028: sum(float(r["price_usd_mt"]) for r in _fc if r["expiry"].startswith("2028")) / 3}


def deck(name, y):
    if name == "westpac":
        if y in d["westpac"]:
            return d["westpac"][y]
        return d["westpac"][2030] * (1 + INFL) ** (y - 2030)
    if name == "req":                            # Australian government, premium HCC fob East Coast, nominal
        a, b = d["req"][2027], d["req"][2031]
        if y <= 2027:
            return a
        if y <= 2031:
            return a + (b - a) * (y - 2027) / 4
        return b * (1 + INFL) ** (y - 2031)
    if name.startswith("kpmg:"):                 # survey median to 2030, then one contributor's long-term real price
        if y <= 2030:
            return kp[f"median_{y}_nominal"] / GRADE
        return float(name[5:]) / GRADE * (1 + INFL) ** (y - 2026)
    if name.startswith("fwd:"):                  # SGX futures for 2027-2028, then a long-term real price
        if y <= 2028:
            return FWD[min(max(y, 2027), 2028)]
        return float(name[4:]) * (1 + INFL) ** (y - 2026)
    if name.startswith("pub:"):                  # public deck: median of futures, KPMG, Australia's REQ and Westpac
        if y <= 2030:                            # for 2027-2030, then a long-term real price
            from statistics import median
            v = [deck("kpmg:0", y), deck("req", y), deck("westpac", y)]
            if y <= 2028:
                v.append(FWD[min(max(y, 2027), 2028)])
            return median(v) + PUB_ADD.get(y, 0.0)
        return float(name[4:]) * (1 + INFL) ** (y - 2026) * (1 + REAL_ESC) ** max(0, y - 2030)
    if name.startswith("flat:"):                 # a flat benchmark in today's dollars
        return float(name[5:]) * (1 + INFL) ** (y - 2026)
    return d["spot"][2026] * (1 + INFL) ** (y - 2026)


def flow(y, t, rel, deck_name):
    esc = (1 + INFL) ** (y - 2026)
    cesc = esc * (1 + REAL_ESC) ** max(0, y - 2030)    # costs escalate with the anchor, from 2031
    plv = deck(deck_name, y) * ST_PER_MT
    idx = rel * plv
    gap = MB.PAC_GAP * esc
    hva = t["Mine 4"] + t["Blue Creek"]
    atl = min(MB.ATLANTIC_SHARE * MB.TONS_27, hva)
    hva_px = (atl * idx + (hva - atl) * (idx - gap)) / hva if hva else 0
    price = {"Mine 7": plv * (M7_FACTOR(y) if M7_FACTOR else 1.0), "Mine 4": hva_px, "Blue Creek": hva_px}
    if ATL_FIRST and t["Mine 4"] > 0:
        a4 = min(atl, t["Mine 4"])
        price["Mine 4"] = (a4 * idx + (t["Mine 4"] - a4) * (idx - gap)) / t["Mine 4"]
        rest = atl - a4
        price["Blue Creek"] = (rest * idx + (t["Blue Creek"] - rest) * (idx - gap)) / t["Blue Creek"] if t["Blue Creek"] else 0
    fixed = {"Mine 7": MB.LEG_FIXED, "Mine 4": MB.LEG_FIXED, "Blue Creek": MB.BC_FIXED}
    per = {}
    for k, q in t.items():
        if q <= 0:
            per[k] = (0, 0, 0)
            continue
        r = q * price[k]
        e = r - q * fixed[k] * cesc - MB.V.COST_VAR * r - (MB.V.E45X_PER_ST * q * esc if (y > 2029 or NO_45X) else 0) \
            - MB.SGA_PER_ST * q * cesc
        f = e - MB.CAPEX_PER_ST * q * cesc - MB.V.TAX * max(0.0, e - MB.DA_PER_ST * q)
        per[k] = (r, e, f)
    return per


def value(rate, rel_path, deck_name, extra_m7=0.0, by_mine=False):
    pv = {"Mine 7": 0.0, "Mine 4": 0.0, "Blue Creek": 0.0}
    for y, t in MB.schedule(True, extra_m7):
        per = flow(y, t, rel_path(y), deck_name)
        if IDLE:
            per = {k: (v if v[2] > 0 else (0, 0, 0)) for k, v in per.items()}
        tot = sum(v[2] for v in per.values())
        scale = 1.0 if tot > 0 else 0.0          # a company year that loses cash counts as zero
        for k, v in per.items():
            pv[k] += scale * v[2] / (1 + rate) ** (y - 2026)
    nc = m["cash_2026_09_30_musd"] - m["special_dividend_musd"] - m["regular_dividend_q4_musd"] \
        - m["senior_notes_musd"] - m["finance_leases_musd"]
    if by_mine:
        return pv, nc - MB.ARO
    return (sum(pv.values()) + nc - MB.ARO) / SH


DECKS = {f"kpmg:{v}": 1 / len(BROKERS) for v in BROKERS.values()}
RELS = {"stays 69%": (0.5, MB.stays), "back to 79% by 2029": (0.5, MB.recovers)}
M7 = {"no more Mine 7 coal": (0.25, 0.0), "+20 Mt (its 2022-25 replacement pace)": (0.5, 20.0), "+40 Mt": (0.25, 40.0)}


def tree(rate):
    out = []
    for dn, pd in DECKS.items():
        for rn, (pr, path) in RELS.items():
            for mn, (pm, ext) in M7.items():
                out.append((dn, rn, mn, pd * pr * pm, value(rate, path, dn, ext)))
    return out


def ev(rate):
    return sum(p * v for *_, p, v in tree(rate))


if __name__ == "__main__":
    for y in (2027, 2028, 2030, 2035):
        print(f"{y}: Westpac PLV ${deck('westpac', y):.1f}/mt, spot held real ${deck('spot', y):.1f}/mt")
    t = tree(CAPM)
    t_sorted = sorted(t, key=lambda x: x[4])
    print("\nSixty outcomes at 8.30% nominal, lowest to highest:")
    cum, rows_out = 0.0, []
    for dn, rn, mn, p, v in t_sorted:
        cum += p
        rows_out.append([dn, rn, mn, round(p, 4), round(v, 2), round(cum, 4)])
        pass
    save("scenario_tree.csv", ["deck", "relativity", "mine7", "probability", "value", "cumulative"], rows_out)
    e = ev(CAPM)
    below = sum(p for *_, p, v in t if v < PRICE)
    print(f"Probability-weighted value ${e:.2f}; ${PRICE} is above {100*below:.1f}% of the weighted outcomes")

    # rating rule: same three rates and +/-5 point band, applied to the probability-weighted value
    lo, hi = -0.3, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ev(mid) > PRICE else (lo, mid)
    implied = mid
    votes, grid = [], []
    for name, r in (("CAPM", CAPM), ("own history", HIST), ("price-implied", implied)):
        v, hard, soft = ev(r), ev(r + 0.05), ev(max(r - 0.05, 0.001))
        vote = "SELL" if PRICE > soft else ("BUY" if PRICE < hard else "HOLD")
        votes.append(vote)
        grid.append([name, round(100 * r, 2), round(v, 2), round(hard, 2), round(soft, 2), vote])
        print(f"  {name:14s} {100*r:5.2f}%  value ${v:6.2f}  band ${hard:6.2f}-${soft:6.2f}  {vote}")
    save("tree_rating.csv", ["rate_basis", "rate_pct", "value", "value_plus_5", "value_minus_5", "vote"], grid)
    target = e * (1 + CAPM) - 4 * 0.08
    exp_ret = (target + 4 * 0.08) / PRICE - 1
    print(f"Rule: {max(set(votes), key=votes.count)} ({', '.join(votes)}); implied rate {100*implied:.2f}%;"
          f" 12-month value ${target:.2f}; expected return {100*exp_ret:.1f}%")

    # sum of the parts, probability-weighted
    parts = {"Mine 7": 0.0, "Mine 4": 0.0, "Blue Creek": 0.0}
    for dn, pd in DECKS.items():
        for rn, (pr, path) in RELS.items():
            for mn, (pm, ext) in M7.items():
                pv, ncx = value(CAPM, path, dn, ext, by_mine=True)
                for k in parts:
                    parts[k] += pd * pr * pm * pv[k]
    ev_mkt = m["price_close_2026_12_10"] * SH - ncx
    print(f"\nSum of the parts ($m, weighted): " + ", ".join(f"{k} {v:,.0f}" for k, v in parts.items())
          + f"; net cash less ARO {ncx:,.0f}; total {sum(parts.values())+ncx:,.0f}")
    print(f"Market value of the mines at $79.09 (equity less net cash plus ARO): {ev_mkt:,.0f}")
    save("sum_of_parts.csv", ["piece", "value_musd", "per_share"],
         [[k, round(v), round(v / SH, 2)] for k, v in parts.items()] + [["Net cash less ARO", round(ncx), round(ncx / SH, 2)]])

    # what the price needs, one lever at a time, other levers at their central case (spot deck, +20 Mt)
    def solve(f, lo, hi):
        for _ in range(80):
            mid = (lo + hi) / 2
            lo, hi = (mid, hi) if f(mid) < PRICE else (lo, mid)
        return mid
    rel_need_w = solve(lambda r: value(CAPM, lambda y: r, "kpmg:202.5", 20.0), 0.4, 1.5)
    rel_need_s = solve(lambda r: value(CAPM, lambda y: r, "spot", 20.0), 0.4, 1.5)
    lt_need = solve(lambda L: value(CAPM, MB.stays, f"kpmg:{L}", 20.0), 100, 500)
    above = sum(1 for v in BROKERS.values() if v >= lt_need)
    print(f"Long-term price (2026 dollars) the price needs after the survey's median path to 2030, at 69% and +20 Mt: ${lt_need:.0f}/mt;"
          f" {above} of {len(BROKERS)} brokers are at or above it (range ${min(BROKERS.values()):.0f}-${max(BROKERS.values()):.0f}, median $202.5)")
    pct = [v for *_, p, v in sorted(t, key=lambda x: x[4])]
    def q(f):
        c = 0
        for *_, p, v in sorted(t, key=lambda x: x[4]):
            c += p
            if c >= f:
                return v
    print(f"Distribution: 10th percentile ${q(0.1):.2f}, median ${q(0.5):.2f}, 90th ${q(0.9):.2f}")
    checks = {"westpac_stays": value(CAPM, MB.stays, "westpac", 20.0), "westpac_recovers": value(CAPM, MB.recovers, "westpac", 20.0),
              "spot_stays": value(CAPM, MB.stays, "spot", 20.0), "spot_recovers": value(CAPM, MB.recovers, "spot", 20.0)}
    print("Checks, +20 Mt: " + ", ".join(f"{k} ${v:.2f}" for k, v in checks.items()))
    ATL_FIRST = True
    parts_atl = {"Mine 7": 0.0, "Mine 4": 0.0, "Blue Creek": 0.0}
    for dn, pd in DECKS.items():
        for rn, (pr, path) in RELS.items():
            for mn, (pm, ext) in M7.items():
                pv, _ = value(CAPM, path, dn, ext, by_mine=True)
                for k in parts_atl:
                    parts_atl[k] += pd * pr * pm * pv[k]
    ATL_FIRST = False
    print("Sum of the parts if Mine 4 supplies the Atlantic tons: " + ", ".join(f"{k} {v:,.0f}" for k, v in parts_atl.items()))
    print(f"Relativity the price needs with +20 Mt at Mine 7: {100*rel_need_w:.1f}% on the broker median path, {100*rel_need_s:.1f}% on spot")
    mid_case = {k: value(CAPM, p, dn, 20.0) for k, (dn, p) in
                {"westpac_stays": ("westpac", MB.stays), "spot_stays": ("spot", MB.stays),
                 "westpac_recovers": ("westpac", MB.recovers), "spot_recovers": ("spot", MB.recovers)}.items()}
    print("Central Mine 7 case: " + ", ".join(f"{k} ${v:.2f}" for k, v in mid_case.items()))
    plv_need = solve(lambda L: value(CAPM, MB.stays, f"flat:{L}", 20.0), 100, 400)
    plv_need0 = solve(lambda L: value(CAPM, MB.stays, f"flat:{L}", 0.0), 100, 400)
    print(f"Flat benchmark (today's dollars) the price needs at 69%: ${plv_need:.0f}/mt with +20 Mt at Mine 7, ${plv_need0:.0f}/mt with none")
    grid = []
    rels = [0.60, 0.65, 0.69, 0.75, 0.80, 0.86, 0.92]
    for L in (180, 200, 220, 240, 260, 280):
        grid.append([L] + [round(value(CAPM, lambda y, r=r: r, f"flat:{L}", 20.0), 2) for r in rels])
        print(f"  ${L}/mt: " + "  ".join(f"{v:7.2f}" for v in grid[-1][1:]))
    save("grid_nominal.csv", ["plv_usd_per_mt_today"] + [f"rel_{int(100*r)}" for r in rels], grid)
    per10 = (value(CAPM, MB.stays, "flat:270", 20.0) - value(CAPM, MB.stays, "flat:260", 20.0))
    per_pt = (value(CAPM, lambda y: 0.70, "flat:260", 20.0) - value(CAPM, lambda y: 0.69, "flat:260", 20.0))
    print(f"At $260/mt and 69%: $10/mt = ${per10:.2f}/share, one relativity point = ${per_pt:.2f}/share")
    base_gap = MB.PAC_GAP
    gaps = {}
    for gname, g in (("narrow", base_gap - 10), ("wide", base_gap + 10)):
        MB.PAC_GAP = g
        gaps[gname] = ev(CAPM)
    MB.PAC_GAP = base_gap
    print(f"Pacific gap $10 narrower: weighted value ${gaps['narrow']:.2f}; $10 wider: ${gaps['wide']:.2f}")
    json.dump({"gaps": gaps, "plv_need": plv_need, "plv_need0": plv_need0, "per10": per10, "per_pt": per_pt, "ev": e, "below": below, "votes": votes, "implied": implied, "target": target, "exp_ret": exp_ret,
               "parts": parts, "ncx": ncx, "ev_mkt": ev_mkt, "rel_need_w": rel_need_w, "rel_need_s": rel_need_s,
               "mid_case": mid_case, "lt_need": lt_need, "above": above, "p10": q(0.1), "p50": q(0.5), "p90": q(0.9), "checks": checks, "parts_atl": parts_atl, "grid": grid, "outcomes": rows_out},
              open(os.path.join(RESULTS, "tree_summary.json"), "w"), indent=1)
