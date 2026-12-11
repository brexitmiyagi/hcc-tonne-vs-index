# How Mine 7's planned life has moved, from its own technical report summaries, and how much coal it has added.
# Reserves are marketable metric tons; production is MSHA (short tons converted to metric).
import json
import os
from common import rows, save, RESULTS, ST_PER_MT

h = rows("mine7_reserve_history.csv")
ms = json.load(open(os.path.join(RESULTS, "msha_summary.json")))
prod = {r[0]: r[1] * ST_PER_MT / 1e6 for r in ms["annual"] if r[0] <= 2025}   # Mine 7, Mt
for r in h:
    print(f"End {r['year_end']}: {r['mine7_reserves_mt']} Mt, planned exhaustion {r['planned_exhaustion'] or 'n/a'}")
res = {int(r["year_end"]): float(r["mine7_reserves_mt"]) for r in h}
out = []
for a, b in ((2021, 2024), (2024, 2025), (2021, 2025)):
    mined = sum(prod[y] for y in range(a + 1, b + 1))
    added = res[b] - res[a] + mined
    out.append([f"{a}-{b}", round(mined, 2), round(added, 2), round(100 * added / mined)])
    print(f"{a}-{b}: Mine 7 mined {mined:.2f} Mt, reserves {res[a]} -> {res[b]}, added {added:.2f} Mt ({100*added/mined:.0f}%)")
save("mine7_replacement.csv", ["period", "mined_mt", "added_mt", "replacement_pct"], out)
ahead = 8 * 4.5      # 2026-2033 at the report's 4-4.5 Mt typical year, upper end
print(f"At the 2021-2025 pace, mining about {ahead:.0f} Mt over 2026-2033 would add about {ahead*out[2][3]/100:.0f} Mt")
json.dump({"rows": out, "added_ahead": ahead * out[2][3] / 100}, open(os.path.join(RESULTS, "mine7_summary.json"), "w"), indent=1)
