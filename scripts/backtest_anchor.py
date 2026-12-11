# Does the gap between what the price implies and the cost-curve anchor say anything about the next year?
# For each quarter-end from December 2021 (where my monthly adjusted closes start) to December 2025, I take the
# implied long-term price (implied_history.py, dated rate) less today's central 69% anchor (anchor_range.py), and
# the next 12 months' total return for Warrior and its excess over the S&P 500. 17 overlapping observations, so
# this is a sanity check, not a statistical test. The anchor is today's; I don't have the curve as it stood then.
import json
import os
from statistics import mean
from common import rows, save, RESULTS

ih = json.load(open(os.path.join(RESULTS, "implied_history.json")))["dated"]
ar = json.load(open(os.path.join(RESULTS, "anchor_range.json")))
A = ar["69"]["base"]
px = {r["month"]: (float(r["hcc_adjclose"]), float(r["spx_close"])) for r in rows("monthly_adjclose_hcc_spx.csv")}
out = []
for d, imp in ih.items():
    m = d[:7]
    y, mo = int(m[:4]), int(m[5:])
    m12 = f"{y+1}-{mo:02d}"
    if m in px and m12 in px:
        r = px[m12][0] / px[m][0] - 1
        x = r - (px[m12][1] / px[m][1] - 1)
        out.append((d, imp - A, r, x))
n = len(out)
gx = [o[1] for o in out]
rx = [o[2] for o in out]
xx = [o[3] for o in out]


def corr(a, b):
    ma, mb = mean(a), mean(b)
    num = sum((p - ma) * (q - mb) for p, q in zip(a, b))
    den = (sum((p - ma) ** 2 for p in a) * sum((q - mb) ** 2 for q in b)) ** 0.5
    return num / den


wide = [o for o in out if o[1] >= 10]
above = [o for o in out if o[1] > 0]
below = [o for o in out if o[1] <= 0]
res = {"n": n, "corr_ret": corr(gx, rx), "corr_excess": corr(gx, xx),
       "above": {"n": len(above), "ret": mean(o[2] for o in above), "excess": mean(o[3] for o in above)},
       "wide": {"n": len(wide), "ret": mean(o[2] for o in wide), "excess": mean(o[3] for o in wide)},
       "now_gap": ih[max(ih)] - A,
       "below": {"n": len(below), "ret": mean(o[2] for o in below), "excess": mean(o[3] for o in below)}}
for o in out:
    print(f"  {o[0]}: implied minus anchor ${o[1]:+.0f}, next 12 months {100*o[2]:+.0f}% ({100*o[3]:+.0f}% vs S&P 500)")
print(f"{n} quarters. Correlation of the gap with the next year's return {res['corr_ret']:+.2f}, with excess return {res['corr_excess']:+.2f}")
print(f"Priced above the anchor: {res['above']['n']} quarters, average next-year return {100*res['above']['ret']:+.0f}% ({100*res['above']['excess']:+.0f}% vs S&P)")
print(f"$10 or more above it: {res['wide']['n']} quarters, average {100*res['wide']['ret']:+.0f}% ({100*res['wide']['excess']:+.0f}% vs S&P). Today: ${res['now_gap']:+.0f}")
print(f"At or below it: {res['below']['n']} quarters, average {100*res['below']['ret']:+.0f}% ({100*res['below']['excess']:+.0f}% vs S&P)")
save("backtest_anchor.csv", ["quarter_end", "implied_minus_anchor", "next12m_return", "next12m_excess_vs_spx"],
     [[o[0], round(o[1], 1), round(o[2], 4), round(o[3], 4)] for o in out])
json.dump(res, open(os.path.join(RESULTS, "backtest_anchor.json"), "w"), indent=1)
