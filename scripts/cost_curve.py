# A met coal cost curve from listed exporters' disclosures, solved price by price. For each producer I find the
# premium low-vol price (US$/mt) at which its realized price covers its costs AT THAT PRICE:
#  - Queensland producers pay the tiered Queensland royalty on the A$ price (AUD 0.71), recomputed at each price;
#  - US producers' realized price is a basket of premium low-vol and High Vol A in their own mix, so it depends on
#    the High Vol A relativity; I solve the curve at 69% (today) and at 79%;
#  - 10% of cash cost moves with price, the same assumption as the valuation model.
# Floor = cash breakeven. Full-cycle = cash plus disclosed (or proxied) sustaining capital per ton.
#  - Glencore's steelmaking coal (Elk Valley plus its Australian mines) is priced off the premium index at its own
#    mix discount, with its FOB unit cash cost taken as all-in (no separate royalty);
#  - US volumes are in short tons and are converted to metric tons before weighting.
# Coverage about 147 Mt a year. Russia, Mongolia, Mozambique and private US producers are missing. Mongolia gets a
# bracketing test: all 90 Mt of its 2025 coal exports (coking and thermal) added as the cheapest block on the curve,
# the most it could pull the 90th percentile down. That's a bound, not a cost estimate.
import json
import os
from common import rows, save, RESULTS, ST_PER_MT

AUD, VAR, REL0, HVA0, PLV0_ST = 0.71, 0.10, 155.0 / 225.0, 155.0, 225.0
SCHED = [(float(r["band_from_aud"]), float(r["band_to_aud"]), float(r["marginal_rate"])) for r in rows("qld_royalty_schedule.csv")]


def qld_royalty_aud(price_aud):
    return sum(rate * max(0.0, min(price_aud, hi) - lo) for lo, hi, rate in SCHED)


P = list(rows("cost_curve_inputs.csv"))


def margin(x, plv, rel, full, cost_shift=0.0):
    vol_conv = 1.0
    p0 = float(x["plv_period_usd_mt"])
    if x["region"] == "us":
        w = float(x["w_low"])
        k = float(x["realized_per_t"]) / ((w + (1 - w) * REL0) * p0 * ST_PER_MT)
        realized = k * (w + (1 - w) * rel) * plv * ST_PER_MT
        royalty = 0.0
    elif x["region"] == "qld":
        realized = float(x["realized_per_t"]) * plv / p0
        royalty = qld_royalty_aud(realized / AUD) * AUD
    else:
        realized = float(x["realized_per_t"]) * plv / p0
        royalty = 0.0
    c0 = float(x["cash_cost_ex_qld_royalty_per_t"]) + cost_shift
    cost = c0 * (1 - VAR) + VAR * c0 * plv / p0
    if full:
        cost += float(x["sustaining_per_t"])
    return realized - cost - royalty


def breakeven(x, rel, full, cost_shift=0.0):
    lo, hi = 50.0, 600.0
    for _ in range(80):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if margin(x, m, rel, full, cost_shift) < 0 else (lo, m)
    return (lo + hi) / 2


def pct(pts, q):
    # Each producer's breakeven sits at the midpoint of its volume block; the percentile is interpolated between
    # midpoints, so one producer's cost moves the answer smoothly instead of in a step.
    tot = sum(v for _, v, _ in pts)
    s = sorted(pts)
    mids, c = [], 0.0
    for b, v, n in s:
        mids.append(((c + v / 2) / tot, b, n))
        c += v
    if q <= mids[0][0]:
        return mids[0][1], mids[0][2]
    for (q0, b0, n0), (q1, b1, n1) in zip(mids, mids[1:]):
        if q0 <= q <= q1:
            return b0 + (b1 - b0) * (q - q0) / (q1 - q0), (n1 if q - q0 > q1 - q else n0)
    return mids[-1][1], mids[-1][2]


def mt(x):
    v = float(x["volume_mt_per_year"])
    return v * ST_PER_MT if x["unit"] == "st" else v    # ST_PER_MT is metric tons per short ton


MONGOLIA_MT = 90.0     # all 2025 coal exports (Mongolia Ministry of Economy and Development, Dec 2025 bulletin); an upper bound for coking coal


def curve(rel, full, drop=None, shift=None, mongolia=False):
    pts = [(breakeven(x, rel, full, (10.0 if shift == x["producer"] else 0.0)), mt(x), x["producer"])
           for x in P if x["producer"] != drop]
    if mongolia:
        pts.append((0.0, MONGOLIA_MT, "Mongolia (bracket)"))
    return pts


if __name__ == "__main__":
    out, res = [], {}
    for rel in (0.69, 0.79):
        for full in (False, True):
            pts = curve(rel, full)
            p50, p90 = pct(pts, 0.5), pct(pts, 0.9)
            key = f"{int(rel*100)}_{'full' if full else 'cash'}"
            res[key] = {"p50": p50[0], "p90": p90[0], "p90_producer": p90[1]}
            print(f"Relativity {rel:.0%}, {'full-cycle' if full else 'cash'}: 50th ${p50[0]:.0f}, 90th ${p90[0]:.0f} (at {p90[1]})")
            for b, v, n in sorted(pts):
                out.append([key, n, v, round(b, 1)])
    # fragility of the 90th percentile at 69%
    a10 = pct(curve(0.69, False, shift="Alpha Metallurgical"), 0.9)[0]
    noa = pct(curve(0.69, False, drop="Alpha Metallurgical"), 0.9)[0]
    print(f"Fragility at 69%, cash: Alpha cost +$10 -> 90th ${a10:.0f}; Alpha removed -> 90th ${noa:.0f}")
    glen = pct(curve(0.69, False, drop="Glencore steelmaking coal (Elk Valley and Australia)"), 0.9)[0]
    mon = {k: pct(curve(0.69, f, mongolia=True), 0.9)[0] for k, f in (("cash", False), ("full", True))}
    tot = sum(v for _, v, _ in curve(0.69, False))
    print(f"Coverage {tot:.1f} Mt. Without Glencore the 69% cash 90th would be ${glen:.0f}; with Mongolia's {MONGOLIA_MT} Mt as the"
          f" cheapest block it would be ${mon['cash']:.0f} cash / ${mon['full']:.0f} full-cycle")
    res["no_glencore"], res["mongolia_bracket"], res["coverage_mt"] = glen, mon, tot
    for k in ("69", "79"):
        res[f"anchor_{k}"] = (res[f"{k}_cash"]["p90"] + res[f"{k}_full"]["p90"]) / 2
        print(f"Anchor at {k}% (midpoint of cash and full-cycle 90th percentiles): ${res[f'anchor_{k}']:.0f}")
    print(f"Queensland royalty check: A$200 -> A${qld_royalty_aud(200):.2f}/t ({qld_royalty_aud(200)/200:.1%}), A$320 -> {qld_royalty_aud(320)/320:.2%}")
    res["alpha_plus10"], res["no_alpha"] = a10, noa
    save("cost_curve.csv", ["case", "producer", "mt", "breakeven_plv"], out)
    json.dump(res, open(os.path.join(RESULTS, "cost_curve.json"), "w"), indent=1)
