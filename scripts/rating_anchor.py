# Fair value, the 12-month target and the rating.
# Fair value (DCF, 8.30% CAPM): a public deck for 2027-2030 (median of SGX futures where they exist, the KPMG survey
# median, Australia's Resources and Energy Quarterly and Westpac), then the central cost-curve anchor (anchor_range.py:
# 90th percentile, all ten producers; $229 if High Vol A stays at 69%, $208 if it recovers to 79%). Weighted:
# - High Vol A 50/50 stays at 69% / recovers to 79% by 2029;
# - real cost escalation 50/50 at 0% and 1% a year (lifts the anchor and Warrior's own costs together);
# - Mine 7 reserve additions 25/50/25 at 0/20/40 Mt;
# - Mine 7 grade 75/25 between full premium and a slide to 86% of the index over 2030-2033 (the technical report's
#   engineer says degradation isn't expected and the premium basis holds; it also says placement moves toward
#   high-vol in the North area, where Area 2 tests about 24% volatile matter).
# 12-month target: the average of two views of a year from now. (1) What the market pays: Warrior's own current
# EV / consensus 2027 EBITDA multiple on my public-deck 2027 EBITDA, plus net cash. (2) The DCF fair value rolled
# forward a year at the cost of equity, less the regular dividend. The multiple alone is biased down for a cyclical,
# since multiples usually rise when earnings fall; the DCF doesn't care where in the cycle the year falls.
# Rating (expected 12-month total return on that target against the 8.30% cost of equity): BUY at 13.3% or more,
# SELL at 3.3% or less, HOLD between.
import json
import os
from statistics import median
import scenario_tree as ST
import mine_by_mine as MB
from common import rows, save, RESULTS

cc = json.load(open(os.path.join(RESULTS, "cost_curve.json")))
ar = json.load(open(os.path.join(RESULTS, "anchor_range.json")))
CAPM, HIST, PRICE = ST.CAPM, ST.HIST, ST.PRICE
A69, A79 = ar["69"]["base"], ar["79"]["base"]
DECK = "pub"
BUY_AT, SELL_AT = CAPM + 0.05, CAPM - 0.05
PATHS = {"stays": (0.5, MB.stays, A69), "recovers": (0.5, MB.recovers, A79)}
ESC = {0.0: 0.5, 0.01: 0.5}
DIV = 4 * 0.08


def slide(end):
    return lambda y: 1.0 if y <= 2030 else (end if y >= 2033 else 1.0 + (end - 1.0) * (y - 2030) / 3)


def flat(level):
    return lambda y: level


GRADE = {"premium": (0.75, None), "slides to 86%": (0.25, slide(0.86))}
NO_DRIFT = {"premium": (1.0, None)}


def ev(rate, paths=PATHS, m7=ST.M7, override=None, grade=GRADE, shift=0.0, deck=None, esc=ESC):
    tot = 0.0
    for g, pe in esc.items():
        ST.REAL_ESC = g
        for _, (pg, fac) in grade.items():
            ST.M7_FACTOR = fac
            for _, (pr, path, anchor) in paths.items():
                L = (override if override is not None else anchor) + shift
                for _, (pm, ext) in m7.items():
                    tot += pe * pg * pr * pm * ST.value(rate, path, f"{deck or DECK}:{L}", ext)
    ST.M7_FACTOR, ST.REAL_ESC = None, 0.0
    return tot


def brokers():
    tot = 0.0
    for _, (pg, fac) in GRADE.items():
        ST.M7_FACTOR = fac
        tot += sum(pg * pr * pm * ST.value(CAPM, path, f"kpmg:{b}", ext) / len(ST.BROKERS)
                   for b in ST.BROKERS.values() for _, (pr, path, _) in PATHS.items() for _, (pm, ext) in ST.M7.items())
    ST.M7_FACTOR = None
    return tot


def rate_of(r):
    return "BUY" if r >= BUY_AT else ("SELL" if r <= SELL_AT else "HOLD")


def solve_need(rel):
    lo, hi = 150.0, 400.0
    for _ in range(60):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if ev(CAPM, {"x": (1.0, (lambda y, r=rel: r), 0.0)}, override=m, esc={0.0: 1.0}) < PRICE else (lo, m)
    return (lo + hi) / 2


if __name__ == "__main__":
    fv = ev(CAPM)
    print("Public deck: " + ", ".join(f"{y} ${ST.deck(f'pub:{A69}', y):.1f}" for y in range(2027, 2031)))
    by_esc = {g: ev(CAPM, esc={g: 1.0}) for g in ESC}
    print(f"Fair value ${fv:.2f} (anchors ${A69:.0f} / ${A79:.0f}); 0% real escalation ${by_esc[0.0]:.2f}, 1% ${by_esc[0.01]:.2f}")
    lo_v = ev(CAPM, {"stays": (0.5, MB.stays, ar["69"]["stress_min"]), "recovers": (0.5, MB.recovers, ar["79"]["stress_min"])}, esc={0.0: 1.0})
    hi_v = ev(CAPM, {"stays": (0.5, MB.stays, ar["69"]["stress_max"]), "recovers": (0.5, MB.recovers, ar["79"]["stress_max"])}, esc={0.01: 1.0})
    print(f"Fair value range: ${lo_v:.2f} (lowest stress anchors, no escalation) to ${hi_v:.2f} (highest stress anchors, 1% escalation)")

    # 12-month target from the multiple the market pays for the group
    cons = {(r["ticker"], r["item"], r["period"]): float(r["value"]) for r in rows("consensus_and_peers.csv")}
    peers = ("AMR", "CNR", "BTU", "METC")
    mults = {t: cons[(t, "tev_musd", "latest")] / cons[(t, "ebitda_musd", "FY2027")] for t in peers}
    m_med = median(mults.values())
    m_own = cons[("HCC", "tev_musd", "latest")] / cons[("HCC", "ebitda_musd", "FY2027")]
    est = json.load(open(os.path.join(RESULTS, "estimates.json")))["rows"]
    eb_pub = [r for r in est if r[0] == 2027 and r[1] == "public deck"][0][4]
    eb_fut = [r for r in est if r[0] == 2027 and r[1] == "futures"][0][4]
    ps = {r["item"]: float(r["value"]) for r in rows("peer_surface_inputs.csv") if r["ticker"] == "HCC" and r["item"] in ("cash", "debt", "shares_m")}
    netcash = ps["cash"] - ps["debt"]
    sh = ps["shares_m"]

    def per_share(mult, eb):
        return (mult * eb + netcash) / sh
    t_mult = per_share(m_own, eb_pub)
    t_dcf = fv * (1 + CAPM) - DIV
    target = (t_mult + t_dcf) / 2
    exp_ret = (target + DIV) / PRICE - 1
    rule = rate_of(exp_ret)
    alt = {"peer median multiple on public deck": per_share(m_med, eb_pub), "peer multiple on futures": per_share(m_med, eb_fut),
           "own multiple on futures": per_share(m_own, eb_fut), "peer multiple on consensus": per_share(m_med, cons[("HCC", "ebitda_musd", "FY2027")])}
    print("Peer EV / 2027 consensus EBITDA: " + ", ".join(f"{t} {v:.2f}x" for t, v in mults.items()) + f"; median {m_med:.2f}x; Warrior {m_own:.2f}x")
    print(f"12-month target ${target:.2f} = average of the multiple view ${t_mult:.2f} and the DCF rolled forward ${t_dcf:.2f}")
    print(f"  multiple view: {m_own:.2f}x x public-deck 2027 EBITDA ${eb_pub:.0f}m + net cash ${netcash:.1f}m over {sh:.3f}m shares = ${t_mult:.2f};"
          f" target expected return {100*exp_ret:.1f}% -> {rule} (BUY at {100*BUY_AT:.1f}%+, SELL at {100*SELL_AT:.1f}% or less)")
    for k, v in alt.items():
        print(f"  {k}: ${v:.2f} ({100*((v+DIV)/PRICE-1):+.0f}%)")
    # timing check: a year from now the market prices 2028, and the company has banked 2027's cash
    eb28 = [r for r in est if r[0] == 2028 and r[1] == "public deck"][0][4]
    fcf27_after_div = [r for r in est if r[0] == 2027 and r[1] == "public deck"][0][6] - DIV * sh
    target28 = (m_own * eb28 + netcash + fcf27_after_div) / sh
    print(f"Timing check: own multiple on public-deck 2028 EBITDA ${eb28:.0f}m = ${(m_own*eb28+netcash)/sh:.2f}; plus 2027 free cash flow"
          f" after the regular dividend (${fcf27_after_div:.0f}m, ${fcf27_after_div/sh:.2f} a share) = ${target28:.2f}")
    # probability: every leaf of the weighted tree, and the share of weight above today's price
    leaves = []
    for g, pe in ESC.items():
        for gk, (pg, fac) in GRADE.items():
            for pk, (pr, path, anchor) in PATHS.items():
                for mk, (pm, ext) in ST.M7.items():
                    v = ev(CAPM, {pk: (1.0, path, anchor)}, m7={mk: (1.0, ext)}, grade={gk: (1.0, fac)}, esc={g: 1.0})
                    leaves.append((v, pe * pg * pr * pm, f"esc {g:.0%}, {gk}, High Vol A {pk}, Mine 7 {mk}"))
    # The tree alone has no long-term price uncertainty, so I add it: the anchor itself gets a distribution over
    # percentile (80th 20%, 85th 30%, 90th 50%) and sample (all ten 60%; without Glencore, without Alpha, with
    # Mongolia and with missing high-cost tons 10% each). These weights are my judgement and are only used here.
    QW = {0.80: 0.2, 0.85: 0.3, 0.90: 0.5}
    SW = {"all ten": 0.6, "without Glencore": 0.1, "without Alpha": 0.1, "with Mongolia": 0.1, "missing high-cost tons": 0.1}
    leaves = []
    for sk, sw in SW.items():
        for q, qw in QW.items():
            a69, a79 = ar["69"]["grid"][f"{sk}|{q}"], ar["79"]["grid"][f"{sk}|{q}"]
            P = {"stays": (MB.stays, a69), "recovers": (MB.recovers, a79)}
            for g, pe in ESC.items():
                for gk, (pg, fac) in GRADE.items():
                    for pk, (path, anchor) in P.items():
                        for mk, (pm, ext) in ST.M7.items():
                            v = ev(CAPM, {pk: (1.0, path, anchor)}, m7={mk: (1.0, ext)}, grade={gk: (1.0, fac)}, esc={g: 1.0})
                            leaves.append((v, sw * qw * pe * pg * 0.5 * pm, (sk, q, g, gk, pk, mk)))
    p_above = sum(w for v, w, _ in leaves if v > PRICE)
    wmean = sum(v * w for v, w, _ in leaves)
    drivers = {}
    for v, w, k in leaves:
        if v > PRICE:
            for i, name in enumerate(("sample", "percentile", "escalation", "grade", "High Vol A", "Mine 7")):
                drivers.setdefault((name, k[i]), 0.0)
                drivers[(name, k[i])] += w
    top = sorted(drivers.items(), key=lambda x: -x[1])
    print(f"Weighted tree with anchor uncertainty: {len(leaves)} cases, weighted mean ${wmean:.2f};"
          f" probability fair value is above ${PRICE}: {100*p_above:.1f}%")
    print("  weight above the price by driver: " + "; ".join(f"{n}={v} {100*w:.1f}pts" for (n, v), w in top[:10]))
    above = [[round(v, 2), w, list(map(str, k))] for v, w, k in leaves if v > PRICE]
    # every leaf, sorted, with its weight and running total, for the distribution chart
    run = 0.0
    dist = []
    for v, w, k in sorted(leaves, key=lambda x: x[0]):
        run += w
        dist.append([round(v, 2), round(w, 6), round(run, 6)])
    save("value_distribution.csv", ["fair_value", "weight", "cumulative_weight"], dist)
    hold_below = (target + DIV) / (1 + SELL_AT)
    buy_below = (target + DIV) / (1 + BUY_AT)
    print(f"HOLD would need a price below ${hold_below:.2f}; BUY below ${buy_below:.2f}. Fair value ${fv:.2f} is {100*(fv/PRICE-1):+.0f}% from the price")

    # what the price needs, the old three-rate vote, sensitivities
    need = {r: solve_need(r) for r in (0.69, 0.79)}
    print(f"Today's price needs ${need[0.69]:.0f} long term at 69% High Vol A, ${need[0.79]:.0f} at 79% (no escalation, grade drift weighted)")
    lo, hi = -0.3, 1.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if ev(mid) > PRICE else (lo, mid)
    implied = mid
    votes = []
    for r in (CAPM, HIST, implied):
        votes.append("SELL" if PRICE > ev(max(r - 0.05, 0.001)) else ("BUY" if PRICE < ev(r + 0.05) else "HOLD"))
    print(f"Price-implied return {100*implied:.2f}%; old three-rate vote {', '.join(votes)}")
    sens = {"no grade drift": ev(CAPM, grade=NO_DRIFT),
            "grade drift weighted 50%": ev(CAPM, grade={"p": (0.5, None), "d": (0.5, slide(0.86))}),
            "futures to 2028 instead of the public deck": ev(CAPM, deck="fwd"),
            "brokers (median path, ten long-term prices)": brokers(),
            "at 9.9% (Seeking Alpha 24-month beta)": ev(0.099)}
    for k, v in sens.items():
        print(f"  {k}: ${v:.2f}")
    # pricing the scarcity: what Mine 7's premium over lower grades is worth, sold at that grade for life
    prem = {"second-tier low-vol (86%)": fv - ev(CAPM, grade={"x": (1.0, flat(0.86))}),
            "High Vol A (69%)": fv - ev(CAPM, grade={"x": (1.0, flat(0.69))})}
    for k, v in prem.items():
        print(f"Mine 7's premium over {k} is worth ${v:.2f} a share")
    G = {}
    for rel in (0.69, 0.79, 0.90):
        for L in (200, 220, 240, 260):
            G[(rel, L)] = ev(CAPM, {"x": (1.0, (lambda y, r=rel: r), L)}, esc={0.0: 1.0})
    for rel in (0.69, 0.79, 0.90):
        print(f"  grid {rel:.0%} (no escalation): " + "  ".join(f"${L} -> ${G[(rel, L)]:.2f}" for L in (200, 220, 240, 260)))
    m7 = {k: ev(CAPM, m7={k: (1.0, x)}) for k, (_, x) in ST.M7.items()}
    rel_only = {"stays": ev(CAPM, {"stays": (1.0, MB.stays, A69)}), "recovers": ev(CAPM, {"recovers": (1.0, MB.recovers, A79)})}
    print("  Mine 7 cases: " + ", ".join(f"{k} ${v:.2f}" for k, v in m7.items()))
    print(f"  High Vol A stays ${rel_only['stays']:.2f}, recovers ${rel_only['recovers']:.2f}")
    save("rating_anchor.csv", ["item", "value"], [["fair_value", round(fv, 2)], ["target", round(target, 2)], ["exp_ret", round(exp_ret, 4)], ["rule", rule]])
    save("sensitivity_grid.csv", ["relativity", "lt_200", "lt_220", "lt_240", "lt_260"],
         [[f"{int(r*100)}%"] + [round(G[(r, L)], 2) for L in (200, 220, 240, 260)] for r in (0.69, 0.79, 0.90)])
    json.dump({"value": fv, "by_esc": {str(k): v for k, v in by_esc.items()}, "range": {"low": lo_v, "high": hi_v},
               "target": target, "t_mult": t_mult, "t_dcf": t_dcf, "exp_ret": exp_ret, "rule": rule, "mults": mults, "m_med": m_med, "m_own": m_own,
               "eb_pub": eb_pub, "eb28": eb28, "target28": target28, "fcf27_after_div": fcf27_after_div, "p_above": p_above, "n_leaves": len(leaves), "wmean": wmean, "drivers": {f"{n}|{v}": w for (n, v), w in top}, "netcash": netcash, "alt": alt, "hold_below": hold_below, "buy_below": buy_below,
               "need": {str(k): v for k, v in need.items()}, "implied": implied, "old_votes": votes, "sens": sens, "prem": prem,
               "grid": {f"{int(r*100)}_{L}": v for (r, L), v in G.items()}, "m7": m7, "rel": rel_only, "anchors": [A69, A79]},
              open(os.path.join(RESULTS, "rating_anchor.json"), "w"), indent=1)
