# The cost curve as a curve: each producer is a block as wide as its output and as tall as its breakeven, lowest
# cost on the left. Two lines, cash and full-cycle, on the 69% High Vol A path. Datawrapper draws it as a step chart
# from these points (each block gives a point at its left edge and one at its right edge).
import csv
import os
from common import save, RESULTS

rows = list(csv.DictReader(open(os.path.join(RESULTS, "cost_curve.csv"))))
out = {}
for case in ("69_cash", "69_full"):
    blocks = sorted([r for r in rows if r["case"] == case], key=lambda r: float(r["breakeven_plv"]))
    x, pts = 0.0, []
    for r in blocks:
        b = float(r["breakeven_plv"])
        pts.append((round(x, 1), b, r["producer"]))
        x += float(r["mt"])
        pts.append((round(x, 1), b, r["producer"]))
    out[case] = pts
    print(f"{case}: {len(pts)//2} producers, {x:.1f} Mt")
# one table on a shared x grid, so both lines sit in one Datawrapper chart
xs = sorted({p[0] for c in out.values() for p in c})
def at(pts, xv):
    v = None
    for px, b, _ in pts:
        if px <= xv:
            v = b
    return v
table = [[xv, at(out["69_cash"], xv), at(out["69_full"], xv)] for xv in xs]
save("cost_curve_steps.csv", ["cumulative_mt", "cash_breakeven", "full_cycle_breakeven"], table)
labels = [[p[2], p[0], p[1]] for i, p in enumerate(out["69_full"]) if i % 2 == 0]
save("cost_curve_labels.csv", ["producer", "starts_at_mt", "full_cycle_breakeven"], labels)
