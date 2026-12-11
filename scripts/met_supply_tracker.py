# US met coal supply from MSHA's quarterly mine production file (MinesProdQuarterly), grouped by operator.
# Mines matched by controller name; Core Natural Resources limited to its met mines (Leer, Leer South, Beckley).
# Blackhawk had no matching rows under that controller name, so it is missing. Raw production, not sales.
import os
import json
from collections import defaultdict
from common import rows, save, RESULTS

q = defaultdict(dict)
for r in rows("msha_met_producers_quarterly.csv"):
    q[r["producer"]][(int(r["year"]), int(r["quarter"]))] = float(r["coal_production_st"]) / 1e6
out = []
tot = {}
for g in sorted(q):
    a, b = q[g][(2025, 3)], q[g][(2026, 3)]
    l4 = sum(q[g][k] for k in [(2025, 4), (2026, 1), (2026, 2), (2026, 3)])
    p4 = sum(q[g][k] for k in [(2024, 4), (2025, 1), (2025, 2), (2025, 3)])
    tot[g] = (p4, l4)
    out.append([g, round(a, 2), round(b, 2), round(b - a, 2), round(p4, 2), round(l4, 2), round(l4 - p4, 2)])
    print(f"{g}: Q3 2025 {a:.2f} Mst, Q3 2026 {b:.2f} Mst ({b-a:+.2f}); last four quarters {l4:.2f} vs {p4:.2f} ({l4-p4:+.2f})")
grow = sum(v[1] - v[0] for v in tot.values())
print(f"Group change, last four quarters vs prior four: {grow:+.2f} Mst; Warrior share of it {(tot['Warrior'][1]-tot['Warrior'][0])/grow:.0%}")
save("met_supply_tracker.csv", ["producer", "q3_2025", "q3_2026", "q3_change", "prior_4q", "last_4q", "change_4q"], out)
save("met_supply_quarterly.csv", ["quarter"] + sorted(q), [[f"{y}Q{k}"] + [round(q[g][(y, k)], 2) for g in sorted(q)]
     for y in (2024, 2025, 2026) for k in (1, 2, 3, 4) if (y, k) in q["Warrior"]])
json.dump({"group_change_4q": round(grow, 2), "warrior_change_4q": round(tot["Warrior"][1] - tot["Warrior"][0], 2)},
          open(os.path.join(RESULTS, "met_supply_tracker.json"), "w"), indent=1)
