# Has Warrior replaced the coal it mines? Reserves at Mines No. 4 and No. 7 from each 10-K (Item 1) against
# what those two mines produced in MSHA data, converted to metric tons.
# Replacement = (change in reserves + production) / production.
import json
import os
from common import rows, save, RESULTS, ST_PER_MT

r = {int(x["year_end"]): float(x["mines_4_and_7_reserves_mt"]) for x in rows("reserve_history.csv")}
ms = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
prod = {row[0]: (row[1] + row[2]) * ST_PER_MT / 1e6 for row in ms["annual"] if row[0] <= 2025}   # Mt, Mine 7 + Mine 4
out = []
for y in range(2022, 2026):
    added = r[y] - r[y - 1] + prod[y]
    out.append([y, r[y - 1], r[y], round(prod[y], 2), round(added, 2), round(100 * added / prod[y], 0)])
    print(f"{y}: reserves {r[y-1]} -> {r[y]} Mt, mined {prod[y]:.2f} Mt, added {added:.2f} Mt ({100*added/prod[y]:.0f}% replacement)")
save("reserve_replacement.csv", ["year", "start_mt", "end_mt", "mined_mt", "added_mt", "replacement_pct"], out)
p3 = sum(prod[y] for y in (2022, 2023, 2024)); a3 = r[2024] - r[2021] + p3
p4 = sum(prod[y] for y in (2022, 2023, 2024, 2025)); a4 = r[2025] - r[2021] + p4
print(f"2022-2024: mined {p3:.2f} Mt, added {a3:.2f} Mt ({100*a3/p3:.0f}%). 2022-2025 incl. the federal leases: {100*a4/p4:.0f}%")
m7 = {r_["mine"]: r_ for r_ in rows("mine_plans_trs.csv")}
m7_24 = float(m7["Mine 7"]["reserves_mt"]); m7_25 = float(next(x for x in rows("reserves_by_mine.csv") if x["mine"] == "Mine 7")["reserves_mt"])
m7_prod25 = ms["annual"][3][1] * ST_PER_MT / 1e6
print(f"Mine 7 alone in 2025: {m7_24} -> {m7_25} Mt while mining {m7_prod25:.2f} Mt: added {m7_25 - m7_24 + m7_prod25:.2f} Mt")
json.dump({"rows": out, "repl_22_24": a3 / p3, "repl_22_25": a4 / p4, "m7_added_2025": m7_25 - m7_24 + m7_prod25,
           "m7_prod25": m7_prod25}, open(os.path.join(RESULTS, "reserve_summary.json"), "w"), indent=1)
