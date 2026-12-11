# US met coal output by coal quality, last four quarters (Q4 2025 to Q3 2026), from MSHA's quarterly mine
# production file. Each mine's grade comes from its owner's 10-K or technical report (source column). Mines with
# no mine-level quality statement stay "not classified". Raw production, not sales, and not every US producer.
import json
import os
from collections import defaultdict
from common import rows, save, RESULTS

m = list(rows("msha_met_mines_by_grade.csv"))
tot = sum(float(r["last4q_st"]) for r in m)
by = defaultdict(float)
for r in m:
    g = r["grade"]
    g = "low-vol" if g == "low-vol" else ("low or mid-vol" if g in ("mid-vol", "low/mid-vol") else
                                          ("high-vol" if g in ("high-vol", "mid/high-vol") else "not classified"))
    by[g] += float(r["last4q_st"])
for g, v in sorted(by.items(), key=lambda x: -x[1]):
    print(f"{g}: {v/1e6:.2f} Mst, {v/tot:.0%}")
low = sorted([r for r in m if r["grade"] == "low-vol"], key=lambda r: -float(r["last4q_st"]))
for r in low:
    print(f"  low-vol: {r['mine']} ({r['producer']}) {float(r['last4q_st'])/1e6:.2f} Mst, {float(r['last4q_st'])/by['low-vol']:.0%} of low-vol")
top2 = sum(float(r["last4q_st"]) for r in low[:2]) / by["low-vol"]
print(f"Total {tot/1e6:.2f} Mst across {len(m)} mines; the two biggest low-vol mines are {top2:.0%} of low-vol")
save("met_supply_by_grade.csv", ["grade", "mst", "share"], [[g, round(v / 1e6, 2), round(v / tot, 3)] for g, v in by.items()])
json.dump({"total": tot / 1e6, "by": {g: v / 1e6 for g, v in by.items()}, "top2_low": top2,
           "mine7_low_share": float(low[0]["last4q_st"]) / by["low-vol"]}, open(os.path.join(RESULTS, "met_supply_by_grade.json"), "w"), indent=1)
