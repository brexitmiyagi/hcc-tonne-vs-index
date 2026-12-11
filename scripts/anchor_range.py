# The long-term anchor: one central case and a set of stress tests around it.
# Central case: the midpoint of cash and full-cycle breakevens at the 90th percentile by volume, on all ten
# producers ($229 if High Vol A stays at 69%, $208 if it recovers to 79%). Real cost escalation is handled in the
# valuation (0% and 1% a year), not here.
# Stress tests (shown as a range, never averaged into the base): the 80th and 85th percentiles; dropping Glencore;
# dropping Alpha; Mongolia's 90 Mt of 2025 coal exports as the cheapest block (low bound); and 15 Mt of missing
# high-cost supply (private US mines, Russia) at the top of the curve (high bound).
import json
import os
import cost_curve as C
from common import save, RESULTS

G = "Glencore steelmaking coal (Elk Valley and Australia)"
A = "Alpha Metallurgical"
TOP_MT = 15.0


def pts(rel, full, case):
    if case == "without Glencore":
        return C.curve(rel, full, drop=G)
    if case == "without Alpha":
        return C.curve(rel, full, drop=A)
    if case == "with Mongolia":
        return C.curve(rel, full, mongolia=True)
    p = C.curve(rel, full)
    if case == "missing high-cost tons":
        p.append((max(b for b, _, _ in p), TOP_MT, "missing high-cost (bracket)"))
    return p


CASES = ("all ten", "without Glencore", "without Alpha", "with Mongolia", "missing high-cost tons")
out, res = [], {}
for rel in (0.69, 0.79):
    key = str(int(rel * 100))
    grid = {}
    for case in CASES:
        cash, full = pts(rel, False, case), pts(rel, True, case)
        for q in (0.80, 0.85, 0.90):
            a = (C.pct(cash, q)[0] + C.pct(full, q)[0]) / 2
            grid[(case, q)] = a
            out.append([f"{int(rel*100)}%", case, f"p{int(q*100)}", round(a, 1)])
    base = grid[("all ten", 0.90)]
    stress = [v for k, v in grid.items() if k != ("all ten", 0.90)]
    res[key] = {"base": base, "stress_min": min(stress), "stress_max": max(stress),
                "p90_cases": {c: grid[(c, 0.90)] for c in CASES},
                "grid": {f"{c}|{q}": v for (c, q), v in grid.items()}}
    print(f"High Vol A {rel:.0%}: central anchor ${base:.0f}; stress tests ${min(stress):.0f}-${max(stress):.0f}; at the 90th percentile: "
          + ", ".join(f"{c} ${grid[(c, 0.90)]:.0f}" for c in CASES))
save("anchor_range.csv", ["path", "sample", "percentile", "anchor_usd_mt"], out)
json.dump(res, open(os.path.join(RESULTS, "anchor_range.json"), "w"), indent=1)
